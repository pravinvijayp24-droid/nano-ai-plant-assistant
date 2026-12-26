"""
Nano AI Plant Assistant — Transfer Learning Training Script (MobileNetV2)
Trains a real image classification model on PlantVillage-compatible datasets.

Usage:
  1) Separate train/val folders:
     python train_model.py --data_dir dataset/train --val_dir dataset/val --epochs 15 --fine_tune_epochs 5

  2) Single folder (auto 80/20 split):
     python train_model.py --data_dir dataset/PlantVillage --split 0.2 --epochs 15 --fine_tune_epochs 5
"""

import argparse
import json
from pathlib import Path

import numpy as np


def parse_args():
    parser = argparse.ArgumentParser(description="Train Nano AI Plant Disease Classifier (MobileNetV2)")
    parser.add_argument("--data_dir", type=str, required=True, help="Path to training dataset directory (class subfolders)")
    parser.add_argument("--val_dir", type=str, default=None, help="Optional separate validation directory")
    parser.add_argument("--split", type=float, default=0.2, help="Validation split when --val_dir is not provided")
    parser.add_argument("--img_size", type=int, default=224, help="Input image size (default: 224)")
    parser.add_argument("--batch_size", type=int, default=32, help="Batch size (default: 32)")
    parser.add_argument("--epochs", type=int, default=15, help="Initial frozen-base training epochs")
    parser.add_argument("--fine_tune_epochs", type=int, default=5, help="Fine-tuning epochs on top layers")
    parser.add_argument("--output_dir", type=str, default="models", help="Output folder for model and labels")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    return parser.parse_args()


def main():
    args = parse_args()
    import tensorflow as tf
    from tensorflow.keras import layers, models

    data_dir = Path(args.data_dir)
    if not data_dir.exists():
        raise FileNotFoundError(f"Training directory not found: {data_dir}")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    img_size = (args.img_size, args.img_size)

    if args.val_dir:
        val_dir = Path(args.val_dir)
        if not val_dir.exists():
            raise FileNotFoundError(f"Validation directory not found: {val_dir}")
        train_ds = tf.keras.utils.image_dataset_from_directory(
            data_dir,
            image_size=img_size,
            batch_size=args.batch_size,
            label_mode="categorical",
            shuffle=True,
            seed=args.seed,
        )
        val_ds = tf.keras.utils.image_dataset_from_directory(
            val_dir,
            image_size=img_size,
            batch_size=args.batch_size,
            label_mode="categorical",
            shuffle=False,
        )
    else:
        train_ds = tf.keras.utils.image_dataset_from_directory(
            data_dir,
            validation_split=args.split,
            subset="training",
            seed=args.seed,
            image_size=img_size,
            batch_size=args.batch_size,
            label_mode="categorical",
        )
        val_ds = tf.keras.utils.image_dataset_from_directory(
            data_dir,
            validation_split=args.split,
            subset="validation",
            seed=args.seed,
            image_size=img_size,
            batch_size=args.batch_size,
            label_mode="categorical",
        )

    class_names = list(train_ds.class_names)
    num_classes = len(class_names)
    print(f"[INFO] Discovered {num_classes} classes: {class_names[:8]}{'...' if num_classes > 8 else ''}")

    AUTOTUNE = tf.data.AUTOTUNE
    train_ds = train_ds.cache().prefetch(buffer_size=AUTOTUNE)
    val_ds = val_ds.cache().prefetch(buffer_size=AUTOTUNE)

    data_augmentation = tf.keras.Sequential([
        layers.RandomFlip("horizontal_and_vertical"),
        layers.RandomRotation(0.15),
        layers.RandomZoom(0.15),
        layers.RandomContrast(0.15),
    ], name="augmentation")

    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(args.img_size, args.img_size, 3),
        include_top=False,
        weights="imagenet",
    )
    base_model.trainable = False

    inputs = layers.Input(shape=(args.img_size, args.img_size, 3))
    x = data_augmentation(inputs)
    x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    x = layers.Dense(256, activation="relu")(x)
    x = layers.Dropout(0.2)(x)
    outputs = layers.Dense(num_classes, activation="softmax")(x)

    model = models.Model(inputs, outputs, name="nano_ai_plant_mobilenetv2")
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy", tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3_accuracy")],
    )

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=2, min_lr=1e-6),
    ]

    print("[INFO] Stage 1: Training classification head...")
    history1 = model.fit(train_ds, validation_data=val_ds, epochs=args.epochs, callbacks=callbacks)

    history2 = None
    if args.fine_tune_epochs > 0:
        print("[INFO] Stage 2: Fine-tuning top MobileNetV2 layers...")
        base_model.trainable = True
        for layer in base_model.layers[:-30]:
            layer.trainable = False

        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
            loss="categorical_crossentropy",
            metrics=["accuracy", tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3_accuracy")],
        )
        history2 = model.fit(train_ds, validation_data=val_ds, epochs=args.fine_tune_epochs, callbacks=callbacks)

    print("[INFO] Evaluating best model on validation set...")
    val_loss, val_acc, val_top3 = model.evaluate(val_ds, verbose=0)

    # Save model (Keras native format)
    model_path = output_dir / "plant_disease_model.keras"
    model.save(model_path)

    # Save exact class labels & preprocessing metadata
    labels_payload = {
        "_is_template": False,
        "model_architecture": "MobileNetV2 Transfer Learning",
        "model_file": model_path.name,
        "input_size": [args.img_size, args.img_size],
        "preprocessing": "internal_mobilenet_v2",
        "num_classes": num_classes,
        "classes": class_names,
    }
    labels_path = output_dir / "class_labels.json"
    labels_path.write_text(json.dumps(labels_payload, indent=2), encoding="utf-8")

    # Optional macro F1 score via scikit-learn
    macro_f1 = None
    try:
        from sklearn.metrics import f1_score
        y_true, y_pred = [], []
        for batch_x, batch_y in val_ds:
            preds = model.predict(batch_x, verbose=0)
            y_true.extend(np.argmax(batch_y.numpy(), axis=1).tolist())
            y_pred.extend(np.argmax(preds, axis=1).tolist())
        macro_f1 = float(f1_score(y_true, y_pred, average="macro"))
    except Exception as exc:
        print(f"[WARN] Could not compute macro F1 score: {exc}")

    metrics_payload = {
        "validation_loss": round(float(val_loss), 4),
        "validation_accuracy": round(float(val_acc), 4),
        "validation_top3_accuracy": round(float(val_top3), 4),
        "macro_f1": round(macro_f1, 4) if macro_f1 is not None else None,
        "num_classes": num_classes,
        "epochs_stage1": len(history1.history.get("accuracy", [])),
        "epochs_stage2": len(history2.history.get("accuracy", [])) if history2 else 0,
    }
    (output_dir / "evaluation_metrics.json").write_text(
        json.dumps(metrics_payload, indent=2), encoding="utf-8"
    )

    # Save training curves plot if matplotlib is installed
    try:
        import matplotlib.pyplot as plt
        acc = history1.history["accuracy"] + (history2.history["accuracy"] if history2 else [])
        val_acc_h = history1.history["val_accuracy"] + (history2.history["val_accuracy"] if history2 else [])
        loss = history1.history["loss"] + (history2.history["loss"] if history2 else [])
        val_loss_h = history1.history["val_loss"] + (history2.history["val_loss"] if history2 else [])

        fig, axes = plt.subplots(1, 2, figsize=(11, 4))
        axes[0].plot(acc, label="Train Accuracy")
        axes[0].plot(val_acc_h, label="Val Accuracy")
        axes[0].set_title("Model Accuracy")
        axes[0].set_xlabel("Epoch")
        axes[0].legend()
        axes[1].plot(loss, label="Train Loss")
        axes[1].plot(val_loss_h, label="Val Loss")
        axes[1].set_title("Model Loss")
        axes[1].set_xlabel("Epoch")
        axes[1].legend()
        fig.tight_layout()
        fig.savefig(output_dir / "training_history.png", dpi=150)
        plt.close(fig)
    except Exception as exc:
        print(f"[WARN] Could not save training plot: {exc}")

    print("\n[DONE] Model training complete!")
    print(f"  Model saved:   {model_path}")
    print(f"  Labels saved:  {labels_path}")
    print(f"  Val Accuracy:  {val_acc * 100:.2f}%")
    print(f"  Top-3 Acc:     {val_top3 * 100:.2f}%")
    if macro_f1 is not None:
        print(f"  Macro F1:      {macro_f1:.4f}")


if __name__ == "__main__":
    main()
