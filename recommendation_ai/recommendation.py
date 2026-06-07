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

from tensorflow.keras.models import load_model
from products.models import (
    Product,
    UserProductInteraction
)


def get_recommendations(user):

    model = load_model(
        'ai_models/recommendation_model.keras'
    )

    products = Product.objects.all()

    product_ids = list(
        products.values_list(
            'id',
            flat=True
        )
    )

    viewed_products = list(
        UserProductInteraction.objects.filter(
            user=user
        ).values_list(
            'product_id',
            flat=True
        )
    )

    user_vector = []

    for pid in product_ids:

        if pid in viewed_products:
            user_vector.append(1)
        else:
            user_vector.append(0)

    user_vector = np.array(
        [user_vector]
    )

    predictions = model.predict(
        user_vector
    )[0]

    recommended_products = []

    for i, score in enumerate(predictions):

        if (score > 0.5 and product_ids[i] not in viewed_products):

            product = Product.objects.get(
                id=product_ids[i]
            )

            recommended_products.append(
                product
            )

    return recommended_products