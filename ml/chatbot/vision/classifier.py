"""Skin-condition image classifier (DINOv2-base fine-tuned on DermNet, 23 classes); see train_skin.py."""
import json
import os

import torch
from PIL import Image, ImageOps
from torchvision import transforms
from transformers import Dinov2ForImageClassification

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(HERE, "models", "dermnet_dinov2")


class SkinClassifier:
    def __init__(self, path=MODEL_DIR, device="cuda", size=224):
        cfg = json.load(open(os.path.join(path, "preprocessor_config.json")))
        self.model = Dinov2ForImageClassification.from_pretrained(path, torch_dtype=torch.float16).to(device).eval()
        self.labels = [self.model.config.id2label[i] for i in range(self.model.config.num_labels)]
        self.device = device
        self.tf = transforms.Compose([
            transforms.Resize(int(size * 1.14)), transforms.CenterCrop(size), transforms.ToTensor(),
            transforms.Normalize(cfg["image_mean"], cfg["image_std"])])

    @torch.no_grad()
    def predict(self, image, k=3):
        """image: path or PIL image -> [(label, probability)] top k (probabilities averaged over a flip)."""
        img = Image.open(image) if isinstance(image, str) else image
        img = ImageOps.exif_transpose(img).convert("RGB")
        x = self.tf(img).unsqueeze(0).to(self.device, torch.float16)
        p = (self.model(pixel_values=x).logits.float().softmax(-1) +
             self.model(pixel_values=x.flip(-1)).logits.float().softmax(-1))[0] / 2
        top = torch.topk(p, k)
        return [(self.labels[i], float(v)) for v, i in zip(top.values.tolist(), top.indices.tolist())]


class MockClassifier:
    def __init__(self, label="Eczema Photos"):
        self.label = label
        self.calls = []

    def predict(self, image, k=3):
        self.calls.append(image)
        return [(self.label, 0.72), ("Psoriasis pictures Lichen Planus and related diseases", 0.15),
                ("Tinea Ringworm Candidiasis and other Fungal Infections", 0.05)][:k]
