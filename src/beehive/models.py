"""Model factory for Pipeline A, and the frozen feature extractor of Pipeline B."""

from __future__ import annotations

from dataclasses import dataclass

# timm names. The report writes "vit_base_patch16_22", a truncated vit_base_patch16_224.
PIPELINE_A_MODELS: dict[str, str] = {
    "vit_base_patch16_224": "vit_base_patch16_224.augreg2_in21k_ft_in1k",
    "efficientnet_b3": "efficientnet_b3.ra2_in1k",
    "regnety_040": "regnety_040.ra3_in1k",
    "densenet121": "densenet121.ra_in1k",
}
DISPLAY_NAMES = {
    "vit_base_patch16_224": "ViT-Base/16",
    "efficientnet_b3": "EfficientNet-B3",
    "regnety_040": "RegNetY-040",
    "densenet121": "DenseNet121",
    "cnn1d": "1D-CNN (mốc dưới)",
    "logreg": "Logistic Regression",
    "knn": "KNN",
    "svm_rbf": "SVM (RBF)",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
}
# Pipeline B: the classic torchvision ImageNet weights of ResNet50, frozen.
EXTRACTOR = "resnet50.tv_in1k"
EXTRACTOR_DIM = 2048


@dataclass(frozen=True)
class TrainSettings:
    """Chosen by this rewrite (the report does not list them); same for every model."""

    epochs: int = 15
    batch_size: int = 32
    lr: float = 3e-4
    lr_vit: float = 5e-5
    weight_decay: float = 0.05
    warmup_epochs: int = 1
    label_smoothing: float = 0.0
    grad_checkpointing: tuple[str, ...] = ("vit_base_patch16_224",)


def create_image_model(name: str, num_classes: int, pretrained: bool = True):
    import timm

    if name not in PIPELINE_A_MODELS:
        raise KeyError(f"unknown model {name!r}; choose from {sorted(PIPELINE_A_MODELS)}")
    return timm.create_model(PIPELINE_A_MODELS[name], pretrained=pretrained, num_classes=num_classes)


def create_extractor(pretrained: bool = True):
    """ResNet50 without its classifier: (batch, 3, 224, 224) -> (batch, 2048)."""
    import timm

    model = timm.create_model(EXTRACTOR, pretrained=pretrained, num_classes=0)
    model.eval()
    for p in model.parameters():
        p.requires_grad_(False)
    return model


def create_cnn1d(num_classes: int, n_mels: int = 128):
    """Compact temporal CNN on the Mel-band sequence (report: lower-bound baseline).

    Input (batch, 128 mels, frames): each frame's 128 Mel values are the channels and
    the convolution runs along time.
    """
    import torch.nn as nn

    def block(cin, cout):
        return nn.Sequential(nn.Conv1d(cin, cout, 5, padding=2), nn.BatchNorm1d(cout), nn.ReLU(inplace=True), nn.MaxPool1d(2))

    return nn.Sequential(
        nn.BatchNorm1d(n_mels),
        block(n_mels, 128),
        block(128, 128),
        block(128, 256),
        nn.AdaptiveAvgPool1d(1),
        nn.Flatten(),
        nn.Dropout(0.3),
        nn.Linear(256, num_classes),
    )
