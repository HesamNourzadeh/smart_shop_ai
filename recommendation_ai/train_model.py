import os
import sys
import django
import numpy as np
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.append(BASE_DIR)

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'core.settings'
)

django.setup()

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
from tensorflow.keras.models import save_model

from django.contrib.auth.models import User
from products.models import (
    Product,
    UserProductInteraction
)

# ------------------------
# Prepare Dataset
# ------------------------

users = User.objects.all()
products = Product.objects.all()

product_ids = list(
    products.values_list(
        'id',
        flat=True
    )
)

X = []
y = []

for user in users:

    viewed_products = list(
        UserProductInteraction.objects.filter(
            user=user
        ).values_list(
            'product_id',
            flat=True
        )
    )

    for product_id in product_ids:

        row = []

        for pid in product_ids:

            if pid in viewed_products:
                row.append(1)
            else:
                row.append(0)

        X.append(row)

        if product_id in viewed_products:
            y.append(1)
        else:
            y.append(0)

X = np.array(X)
y = np.array(y)

print("Dataset Ready")

# ------------------------
# Neural Network
# ------------------------

model = Sequential()

model.add(
    Dense(
        64,
        activation='relu',
        input_shape=(len(product_ids),)
    )
)

model.add(
    Dense(
        32,
        activation='relu'
    )
)

model.add(
    Dense(
        1,
        activation='sigmoid'
    )
)

model.compile(
    optimizer='adam',
    loss='binary_crossentropy',
    metrics=['accuracy']
)

# ------------------------
# Train
# ------------------------

model.fit(
    X,
    y,
    epochs=20,
    batch_size=8
)

# ------------------------
# Save Model
# ------------------------

model.save(
    'ai_models/recommendation_model.keras'
)

print("AI Model Saved!")