import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras import layers, models

# Configuración
path_dataset = "dataset_clasificador"

# Generador con aumentos para mejorar la precisión con la ESP32
datagen = ImageDataGenerator(
    preprocessing_function=preprocess_input,
    validation_split=0.2,
    rotation_range=20,
    horizontal_flip=True
)

train_gen = datagen.flow_from_directory(path_dataset, target_size=(224, 224), subset='training')
val_gen = datagen.flow_from_directory(path_dataset, target_size=(224, 224), subset='validation')

# Modelo
base = MobileNetV2(weights='imagenet', include_top=False, input_shape=(224, 224, 3))
base.trainable = False 

model = models.Sequential([
    base,
    layers.GlobalAveragePooling2D(),
    layers.Dense(3, activation='softmax') # 3 clases: maduro, semimaduro, verde
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
model.fit(train_gen, validation_data=val_gen, epochs=10)

model.save("modelos_entrenados/clasificador_madurez.keras")
print("Entrenamiento completado y modelo guardado.")