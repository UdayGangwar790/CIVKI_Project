import json
from pathlib import Path
from typing import Any, Dict

import torch
from torch import nn
from transformers import AutoModel, AutoTokenizer, BertConfig


MODEL_DIR = (
    Path(__file__).resolve().parents[1]
    / "models"
    / "best_model_option_a"
)


class MuRILMultiTaskClassifier(nn.Module):
    """Fine-tuned MuRIL encoder with category, severity and risk heads."""

    def __init__(
        self,
        categories: list,
        severities: list,
        risks: list,
    ) -> None:
        super().__init__()

        # From google/muril-base-cased (Apache-2.0), revision afd9f36c.
        # The complete fine-tuned state dict below supplies every parameter.
        config = BertConfig.from_json_file(str(Path(__file__).with_name("muril-base-config.json")))
        self.encoder = AutoModel.from_config(config)

        hidden_size = self.encoder.config.hidden_size

        self.category_head = nn.Linear(hidden_size, len(categories))
        self.severity_head = nn.Linear(hidden_size, len(severities))
        self.risk_head = nn.Linear(hidden_size, len(risks))

    def forward(self, input_ids, attention_mask):
        outputs = self.encoder(
            input_ids=input_ids,
            attention_mask=attention_mask,
        )

        cls_embedding = outputs.last_hidden_state[:, 0, :]

        return (
            self.category_head(cls_embedding),
            self.severity_head(cls_embedding),
            self.risk_head(cls_embedding),
        )


class MuRILInference:
    """Inference adapter for CVKI's fine-tuned MuRIL multitask model."""

    def __init__(self) -> None:
        if not MODEL_DIR.is_dir():
            raise FileNotFoundError(
                f"Fine-tuned MuRIL checkpoint not found: {MODEL_DIR}"
            )

        metadata_path = MODEL_DIR / "training_metadata.json"
        weights_path = MODEL_DIR / "pytorch_model.bin"

        if not metadata_path.is_file():
            raise FileNotFoundError(
                f"Training metadata missing: {metadata_path}"
            )

        if not weights_path.is_file():
            raise FileNotFoundError(
                f"Fine-tuned weights missing: {weights_path}"
            )

        with metadata_path.open("r", encoding="utf-8") as file:
            metadata = json.load(file)

        self.model_name = metadata["model_name"]
        self.max_length = int(metadata.get("max_length", 256))
        self.categories = metadata["categories"]
        self.severities = metadata["severity"]
        self.risks = metadata["risk"]

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        print(f"Loading fine-tuned MuRIL from: {MODEL_DIR}")
        print(f"Device: {self.device}")

        self.tokenizer = AutoTokenizer.from_pretrained(
            str(MODEL_DIR), local_files_only=True,
        )

        self.model = MuRILMultiTaskClassifier(
            categories=self.categories,
            severities=self.severities,
            risks=self.risks,
        )

        state_dict = torch.load(
            weights_path,
            map_location="cpu",
            weights_only=True,
        )

        self.model.load_state_dict(state_dict)
        self.model.to(self.device)
        self.model.eval()

        print("Fine-tuned CVKI MuRIL loaded successfully.")

    @staticmethod
    def _prediction(logits, labels):
        probabilities = torch.softmax(logits, dim=1)[0]
        sorted_probabilities = torch.sort(
            probabilities, descending=True
        ).values

        predicted_id = int(probabilities.argmax().item())

        margin = (
            float(sorted_probabilities[0].item())
            - float(sorted_probabilities[1].item())
        )

        return {
            "label": labels[predicted_id],
            "confidence": round(
                float(probabilities[predicted_id].item()), 4
            ),
            "margin": round(margin, 4),
        }

    @torch.inference_mode()
    def analyze(self, text: str) -> Dict[str, Any]:
        if not isinstance(text, str):
            raise TypeError("Complaint text must be a string")

        if not text.strip():
            raise ValueError("Complaint text cannot be empty")

        encoded = self.tokenizer(
            text,
            truncation=True,
            max_length=self.max_length,
            padding=True,
            return_tensors="pt",
        )

        encoded = {
            key: value.to(self.device)
            for key, value in encoded.items()
        }

        category_logits, severity_logits, risk_logits = self.model(
            encoded["input_ids"],
            encoded["attention_mask"],
        )

        category = self._prediction(
            category_logits, self.categories
        )
        severity = self._prediction(
            severity_logits, self.severities
        )
        risk = self._prediction(
            risk_logits, self.risks
        )

        return {
            "text": text,
            "category": category["label"],
            "category_confidence": category["confidence"],
            "category_margin": category["margin"],
            "severity": severity["label"],
            "severity_confidence": severity["confidence"],
            "severity_margin": severity["margin"],
            "risk": risk["label"],
            "risk_confidence": risk["confidence"],
            "risk_margin": risk["margin"],
            "nlp_status": "fine_tuned",
            "model": self.model_name,
        }


def main() -> None:
    inference = MuRILInference()

    examples = [
        "Road par ek bada khula manhole hai jisme koi bhi gir sakta hai.",
        "The road sign is broken and drivers cannot read it.",
        "Heavy rain ke baad road par bahut zyada paani bhar gaya hai.",
        "There is garbage accumulating near the market road.",
    ]

    for complaint in examples:
        print("\nComplaint:", complaint)
        print(json.dumps(
            inference.analyze(complaint),
            indent=2,
            ensure_ascii=False,
        ))


if __name__ == "__main__":
    main()
