# # main.py

# import os
# import json

# from dotenv import load_dotenv
# from openai import OpenAI

# from prompt import ALLOCATION_PROMPT
# from model import allocate_with_ai


# def normalize_locker_space(raw_space: dict) -> dict:
#     """
#     Convert raw locker_space from backend into a normalized schema for the AI.
#     - Keep dimensions but rename to height_cm, width_cm, depth_cm
#     - Convert weight_capacity number into string like '20kg'
#     - Keep temperature_select_type as temperature_type
#     """
#     return {
#         "space_id": raw_space.get("space_id"),
#         "locker_size": raw_space.get("locker_size"),
#         "height_cm": raw_space.get("dimensions_height"),
#         "width_cm": raw_space.get("dimension_width"),
#         "depth_cm": raw_space.get("dimensions_depth"),
#         "volume_litres": raw_space.get("volume"),
#         # add explicit unit for the model
#         "weight_capacity": f"{raw_space.get('weight_capacity')}kg",
#         "temperature_type": raw_space.get("temperature_select_type"),
#         "is_bookable": raw_space.get("is_bookable", True),
#         "curentstatus": raw_space.get("curentstatus"),
#     }


# def build_test_dataset() -> dict:
#     """
#     Returns the full test dataset (basket + locker_spaces) as a Python dict,
#     using the data you provided.
#     """
#     data = {
#         "basket": {
#             "basket_id": "TEST_BASKET_001",
#             "locker_id": 8,
#             "basket_age_restricted_flag": True,
#             "basket_items": [
#                 {
#                     "item_name": "Frozen Pepperoni Pizza",
#                     "item_description": "Large frozen pepperoni pizza that must be stored in the freezer.",
#                     "length_cm": 100,
#                     "width_cm": 100,
#                     "height_cm": 100,
#                     "weight_grams": 10000,
#                     "temperature_requirement": "frozen",
#                     "age_restricted_items": False,
#                     "barcode": "ITEM_FROZEN_PIZZA_001",
#                 },
#                 {
#                     "item_name": "Bottle of Red Wine",
#                     "item_description": "750ml glass bottle of red wine. Adult, age-restricted ambient product.",
#                     "length_cm": 8,
#                     "width_cm": 8,
#                     "height_cm": 30,
#                     "weight_grams": 1200,
#                     "temperature_requirement": "ambient",
#                     "age_restricted_items": True,
#                     "barcode": "ITEM_WINE_001",
#                 },
#                 {
#                     "item_name": "Chilled Milk 1L",
#                     "item_description": "Fresh cow milk 1 litre carton that must be kept chilled in the fridge.",
#                     "length_cm": 10,
#                     "width_cm": 10,
#                     "height_cm": 25,
#                     "weight_grams": 1000,
#                     "temperature_requirement": "chilled",
#                     "age_restricted_items": False,
#                     "barcode": "ITEM_MILK_001",
#                 },
#                 {
#                     "item_name": "Eggs 12-pack",
#                     "item_description": "Carton of 12 eggs. Fragile item that should be kept cold.",
#                     "length_cm": 20,
#                     "width_cm": 15,
#                     "height_cm": 7,
#                     "weight_grams": 700,
#                     "temperature_requirement": "cold",
#                     "age_restricted_items": False,
#                     "barcode": "ITEM_EGGS_001",
#                 },
#                 {
#                     "item_name": "Glass Bottle Orange Juice 1L",
#                     "item_description": "1 litre glass bottle of orange juice. Fragile and must be kept cold.",
#                     "length_cm": 8,
#                     "width_cm": 8,
#                     "height_cm": 28,
#                     "weight_grams": 1500,
#                     "temperature_requirement": "cold",
#                     "age_restricted_items": False,
#                     "barcode": "ITEM_GLASS_JUICE_001",
#                 },
#                 {
#                     "item_name": "Family Pack Potato Chips",
#                     "item_description": "Large family pack of potato crisps. Ambient, light, non-fragile.",
#                     "length_cm": 35,
#                     "width_cm": 10,
#                     "height_cm": 8,
#                     "weight_grams": 300,
#                     "temperature_requirement": "ambient",
#                     "age_restricted_items": False,
#                     "barcode": "ITEM_CHIPS_001",
#                 },
#                 {
#                     "item_name": "6x1.5L Bottled Water Pack",
#                     "item_description": "Shrink-wrapped pack of six 1.5L water bottles. Heavy but non-fragile ambient item.",
#                     "length_cm": 30,
#                     "width_cm": 20,
#                     "height_cm": 30,
#                     "weight_grams": 9000,
#                     "temperature_requirement": "ambient",
#                     "age_restricted_items": False,
#                     "barcode": "ITEM_WATER_PACK_001",
#                 },
#                 {
#                     "item_name": "Oversized Bulk Box",
#                     "item_description": "Very large ambient bulk box that will not fit in small or medium lockers.",
#                     "length_cm": 70,
#                     "width_cm": 60,
#                     "height_cm": 50,
#                     "weight_grams": 8000,
#                     "temperature_requirement": "ambient",
#                     "age_restricted_items": False,
#                     "barcode": "ITEM_OVERSIZE_001",
#                 },
#             ],
#         },
#         "locker_spaces": [
#             {
#                 "space_id": "SMALL_AMBIENT_1",
#                 "locker_size": "Small",
#                 "dimensions_height": 25.0,
#                 "dimension_width": 60.0,
#                 "dimensions_depth": 60.0,
#                 "volume": 90.0,
#                 "weight_capacity": 20.0,
#                 "temperature_select_type": "ambient",
#                 "is_bookable": True,
#                 "curentstatus": "RTU",
#             },
#             {
#                 "space_id": "SMALL_COLD_1",
#                 "locker_size": "Small",
#                 "dimensions_height": 25.0,
#                 "dimension_width": 60.0,
#                 "dimensions_depth": 60.0,
#                 "volume": 90.0,
#                 "weight_capacity": 20.0,
#                 "temperature_select_type": "cooled_ambient",
#                 "is_bookable": True,
#                 "curentstatus": "RTU",
#             },
#             {
#                 "space_id": "SMALL_FROZEN_1",
#                 "locker_size": "Small",
#                 "dimensions_height": 25.0,
#                 "dimension_width": 60.0,
#                 "dimensions_depth": 60.0,
#                 "volume": 90.0,
#                 "weight_capacity": 20.0,
#                 "temperature_select_type": "freezer",
#                 "is_bookable": True,
#                 "curentstatus": "RTU",
#             },
#             {
#                 "space_id": "MEDIUM_COLD_1",
#                 "locker_size": "Medium",
#                 "dimensions_height": 40.0,
#                 "dimension_width": 60.0,
#                 "dimensions_depth": 60.0,
#                 "volume": 144.0,
#                 "weight_capacity": 20.0,
#                 "temperature_select_type": "fridge",
#                 "is_bookable": True,
#                 "curentstatus": "RTU",
#             },
#             {
#                 "space_id": "LARGE_FROZEN_1",
#                 "locker_size": "Large",
#                 "dimensions_height": 60.0,
#                 "dimension_width": 50.0,
#                 "dimensions_depth": 60.0,
#                 "volume": 180.0,
#                 "weight_capacity": 20.0,
#                 "temperature_select_type": "freezer",
#                 "is_bookable": True,
#                 "curentstatus": "RTU",
#             },
#             {
#                 "space_id": "LARGE_AMBIENT_1",
#                 "locker_size": "Large",
#                 "dimensions_height": 60.0,
#                 "dimension_width": 50.0,
#                 "dimensions_depth": 60.0,
#                 "volume": 180.0,
#                 "weight_capacity": 20.0,
#                 "temperature_select_type": "heated_ambient",
#                 "is_bookable": True,
#                 "curentstatus": "RTU",
#             },
#         ],
#     }
#     return data


# def main():
#     # 1) Load environment variables
#     load_dotenv()
#     api_key = os.getenv("OPENAI_API_KEY")
#     if not api_key:
#         raise ValueError("OPENAI_API_KEY is missing in .env")

#     # 2) Create OpenAI client
#     client = OpenAI(api_key=api_key)

#     # 3) Build test dataset
#     raw_data = build_test_dataset()
#     basket = raw_data["basket"]
#     locker_spaces_raw = raw_data["locker_spaces"]

#     # 4) Normalize locker spaces for AI
#     normalized_spaces = [normalize_locker_space(s) for s in locker_spaces_raw]

#     # 5) Prepare JSON strings to inject into the prompt
#     basket_json = json.dumps(basket, ensure_ascii=False)
#     locker_spaces_json = json.dumps(normalized_spaces, ensure_ascii=False)

#     # 6) Fill the prompt template
#     filled_prompt = (
#     ALLOCATION_PROMPT
#     .replace("{basket_json}", basket_json)
#     .replace("{locker_spaces_json}", locker_spaces_json)
# )


#     # 7) Call AI model via model.py
#     result = allocate_with_ai(client, filled_prompt)

#     # 8) Print result
#     print("AI allocation result:")
#     print(json.dumps(result, indent=2))


# if __name__ == "__main__":
#     main()

# main.py

import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from prompt import ALLOCATION_PROMPT
from model import allocate_with_ai
from allocation_utils import add_basket_allocation_status, add_locker_usage, add_remaining_capacity



def normalize_locker_space(raw_space: dict) -> dict:
    """
    Convert raw locker_space from backend into a normalized schema for the AI.
    - Keep dimensions but rename to height_cm, width_cm, depth_cm
    - Convert weight_capacity number into string like '20kg'
    - Keep temperature_select_type as temperature_type
    """
    return {
        "space_id": raw_space.get("space_id"),
        "locker_size": raw_space.get("locker_size"),
        "height_cm": raw_space.get("dimensions_height"),
        "width_cm": raw_space.get("dimension_width"),
        "depth_cm": raw_space.get("dimensions_depth"),
        "volume_litres": raw_space.get("volume"),
        # add explicit unit for the model
        "weight_capacity": f"{raw_space.get('weight_capacity')}kg",
        "temperature_type": raw_space.get("temperature_select_type"),
        "is_bookable": raw_space.get("is_bookable", True),
        "curentstatus": raw_space.get("curentstatus"),
    }


def build_test_dataset() -> dict:
    """
    Returns the full test dataset (basket + locker_spaces) as a Python dict,
    using the data you provided.
    """
    data = {
        "basket": {
            "basket_id": "TEST_BASKET_001",
            "locker_id": 8,
            "basket_age_restricted_flag": True,
            "basket_items": [
                {
                    "item_name": "Frozen Pepperoni Pizza",
                    "item_description": "Large frozen pepperoni pizza that must be stored in the freezer.",
                    "length_cm": 100,
                    "width_cm": 100,
                    "height_cm": 100,
                    "weight_grams": 10000,
                    "temperature_requirement": "frozen",
                    "age_restricted_items": False,
                    "barcode": "ITEM_FROZEN_PIZZA_001",
                },
                {
                    "item_name": "Bottle of Red Wine",
                    "item_description": "750ml glass bottle of red wine. Adult, age-restricted ambient product.",
                    "length_cm": 8,
                    "width_cm": 8,
                    "height_cm": 30,
                    "weight_grams": 1200,
                    "temperature_requirement": "ambient",
                    "age_restricted_items": True,
                    "barcode": "ITEM_WINE_001",
                },
                {
                    "item_name": "Chilled Milk 1L",
                    "item_description": "Fresh cow milk 1 litre carton that must be kept chilled in the fridge.",
                    "length_cm": 10,
                    "width_cm": 10,
                    "height_cm": 25,
                    "weight_grams": 1000,
                    "temperature_requirement": "chilled",
                    "age_restricted_items": False,
                    "barcode": "ITEM_MILK_001",
                },
                {
                    "item_name": "Eggs 12-pack",
                    "item_description": "Carton of 12 eggs. Fragile item that should be kept cold.",
                    "length_cm": 20,
                    "width_cm": 15,
                    "height_cm": 7,
                    "weight_grams": 700,
                    "temperature_requirement": "cold",
                    "age_restricted_items": False,
                    "barcode": "ITEM_EGGS_001",
                },
                {
                    "item_name": "Glass Bottle Orange Juice 1L",
                    "item_description": "1 litre glass bottle of orange juice. Fragile and must be kept cold.",
                    "length_cm": 8,
                    "width_cm": 8,
                    "height_cm": 28,
                    "weight_grams": 1500,
                    "temperature_requirement": "cold",
                    "age_restricted_items": False,
                    "barcode": "ITEM_GLASS_JUICE_001",
                },
                {
                    "item_name": "Family Pack Potato Chips",
                    "item_description": "Large family pack of potato crisps. Ambient, light, non-fragile.",
                    "length_cm": 35,
                    "width_cm": 10,
                    "height_cm": 8,
                    "weight_grams": 300,
                    "temperature_requirement": "ambient",
                    "age_restricted_items": False,
                    "barcode": "ITEM_CHIPS_001",
                },
                {
                    "item_name": "6x1.5L Bottled Water Pack",
                    "item_description": "Shrink-wrapped pack of six 1.5L water bottles. Heavy but non-fragile ambient item.",
                    "length_cm": 34,
                    "width_cm": 20,
                    "height_cm": 30,
                    "weight_grams": 9000,
                    "temperature_requirement": "ambient",
                    "age_restricted_items": False,
                    "barcode": "ITEM_WATER_PACK_001",
                },
                {
                    "item_name": "Oversized Bulk Box",
                    "item_description": "Very large ambient bulk box that will not fit in small or medium lockers.",
                    "length_cm": 70,
                    "width_cm": 60,
                    "height_cm": 50,
                    "weight_grams": 8000,
                    "temperature_requirement": "ambient",
                    "age_restricted_items": False,
                    "barcode": "ITEM_OVERSIZE_001",
                },
            ],
        },
        "locker_spaces": [
            {
                "space_id": "SMALL_AMBIENT_1",
                "locker_size": "Small",
                "dimensions_height": 25.0,
                "dimension_width": 60.0,
                "dimensions_depth": 60.0,
                "volume": 90.0,
                "weight_capacity": 20.0,
                "temperature_select_type": "ambient",
                "is_bookable": True,
                "curentstatus": "RTU",
            },
            {
                "space_id": "SMALL_COLD_1",
                "locker_size": "Small",
                "dimensions_height": 25.0,
                "dimension_width": 60.0,
                "dimensions_depth": 60.0,
                "volume": 90.0,
                "weight_capacity": 20.0,
                "temperature_select_type": "cooled_ambient",
                "is_bookable": True,
                "curentstatus": "RTU",
            },
            {
                "space_id": "SMALL_FROZEN_1",
                "locker_size": "Small",
                "dimensions_height": 25.0,
                "dimension_width": 60.0,
                "dimensions_depth": 60.0,
                "volume": 90.0,
                "weight_capacity": 20.0,
                "temperature_select_type": "freezer",
                "is_bookable": True,
                "curentstatus": "RTU",
            },
            {
                "space_id": "MEDIUM_COLD_1",
                "locker_size": "Medium",
                "dimensions_height": 40.0,
                "dimension_width": 60.0,
                "dimensions_depth": 60.0,
                "volume": 144.0,
                "weight_capacity": 20.0,
                "temperature_select_type": "fridge",
                "is_bookable": True,
                "curentstatus": "RTU",
            },
            {
                "space_id": "LARGE_FROZEN_1",
                "locker_size": "Large",
                "dimensions_height": 60.0,
                "dimension_width": 50.0,
                "dimensions_depth": 60.0,
                "volume": 180.0,
                "weight_capacity": 20.0,
                "temperature_select_type": "freezer",
                "is_bookable": True,
                "curentstatus": "RTU",
            },
            {
                "locker_size": "One size (35)",
                "space_id": "ONE_SIZE_35",
                "dimensions_height": 35.0,
                "dimension_width": 60.0,
                "dimensions_depth": 60.0,
                "volume": 126.0,
                "weight_capacity": 20.0,
                "temperature_select_type": "ambient",
                "is_bookable": True,
                "curentstatus": "RTU",
     },

            {
                "space_id": "LARGE_AMBIENT_1",
                "locker_size": "Large",
                "dimensions_height": 60.0,
                "dimension_width": 50.0,
                "dimensions_depth": 60.0,
                "volume": 180.0,
                "weight_capacity": 20.0,
                "temperature_select_type": "heated_ambient",
                "is_bookable": True,
                "curentstatus": "RTU",
            },
        ],
    }
    return data


def main():
    # 1) Load environment variables
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing in .env")

    # 2) Create OpenAI client
    client = OpenAI(api_key=api_key)

    # 3) Build test dataset
    raw_data = build_test_dataset()
    basket = raw_data["basket"]
    locker_spaces_raw = raw_data["locker_spaces"]

    # 4) Normalize locker spaces for AI
    normalized_spaces = [normalize_locker_space(s) for s in locker_spaces_raw]

    # 5) Prepare JSON strings to inject into the prompt
    basket_json = json.dumps(basket, ensure_ascii=False)
    locker_spaces_json = json.dumps(normalized_spaces, ensure_ascii=False)

    # 6) Fill the prompt template
    filled_prompt = (
        ALLOCATION_PROMPT
        .replace("{basket_json}", basket_json)
        .replace("{locker_spaces_json}", locker_spaces_json)
    )

    # 7) Call AI model via model.py
    result = allocate_with_ai(client, filled_prompt)

    # 7.1) Add basket_allocation_status using Python helper
    result = add_basket_allocation_status(result)

    result = add_locker_usage(result)

    result = add_remaining_capacity(result, basket=basket, locker_spaces=normalized_spaces)


    # 8) Print result
    print("AI allocation result:")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
