"""Shared Siamese network, matching the topology of the original model.h5."""

from tensorflow import keras
from tensorflow.keras import layers, ops

INPUT_SHAPE = (112, 92, 1)
THRESHOLD = 0.5


def encoder():
    image = keras.Input(INPUT_SHAPE)
    x = layers.Conv2D(64, 3, strides=2, activation="relu")(image)
    x = layers.MaxPooling2D(3, strides=2)(x)
    for index, size in enumerate((16, 16, 32, 32, 48, 48, 64, 64), start=2):
        squeezed = layers.Conv2D(size, 1, activation="relu")(x)
        squeezed = layers.BatchNormalization()(squeezed)
        narrow = layers.Conv2D(size * 4, 1, activation="relu")(squeezed)
        wide = layers.Conv2D(size * 4, 3, padding="same", activation="relu")(squeezed)
        x = layers.concatenate([narrow, wide])
        if index == 5:
            x = layers.MaxPooling2D(3, strides=2)(x)

    x = layers.Dropout(0.5)(x)
    x = layers.Conv2D(1000, 1, activation="relu")(x)
    x = layers.BatchNormalization()(x)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.1)(x)
    return keras.Model(image, layers.Dense(128, activation="relu")(x))


def create_model():
    left, right = keras.Input(INPUT_SHAPE), keras.Input(INPUT_SHAPE)
    shared = encoder()
    squared = ops.sum(ops.square(shared(left) - shared(right)), axis=1, keepdims=True)
    distance = ops.sqrt(ops.maximum(squared, keras.backend.epsilon()))
    return keras.Model([left, right], distance)
