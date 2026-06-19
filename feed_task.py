from data import CATEGORIES, PRODUCTS

from datetime import datetime

import xml.etree.ElementTree as ET

from pprint import pprint


# Пункт 10: Специальные символы
def format_special_symbols_string(editable_str: str, reverse: bool = False) -> str:

    # < и > не могут быть заменены, посколку тогда xml формат будет нарушен
    replacement_symbols = {
        "<": "&lt;", 
        ">": "&gt;", 
        "&": "&amp;", 
        "\"": "&quot;"
    } 
    
    if reverse:
        replacement_symbols = {v: k for k, v in replacement_symbols.items()}


    return_str = editable_str

    for symbol, special_symbol in replacement_symbols.items():
        return_str = return_str.replace(symbol, special_symbol)

    return return_str


# Пункт 9: Формирование предложения
def build_offer_xml(product: dict) -> str:
    """
    Формурует xml на основе данных продукта для yandex direct

    Args:
        product (dict): Данные продукта

    Returns:
        str: xml сформированного оффера
    """

    offer_xml = ''


    # Пункт 6: Наличие товара
    offer_xml += (
        f'<offer id="{product["id"]}" '
        f'available="{"true" if product["stock"] > 0 else "false"}">'
    )

    offer_xml += (
        f"<url>"
        f'https://example.test/products/{product["slug"]}/'
        f"</url>"
    )
    

    # Пункт 7: Цена
    price = float(product["price"].replace(",", "."))

    if price > 0:
        offer_xml += f"<price>{float(price):.2f}</price>"


    # Пункт 8: Старая цена
    old_price = float(product["old_price"]) if product["old_price"] else None

    if old_price and old_price > 0 and old_price > price:
        offer_xml += f'<oldprice>{product["old_price"]}</oldprice>'

    
    product_name_formatted = format_special_symbols_string(product["name"], False)
    product_description_formatted = format_special_symbols_string(product["description"], False)

    offer_xml += "<currencyId>RUB</currencyId>"
    offer_xml += f'<categoryId>{product["category_id"]}</categoryId>'
    offer_xml += f'<picture>{product["image_url"]}</picture>'
    offer_xml += f'<name>{product_name_formatted}</name>'
    
    # Пункт 11: Описание
    offer_xml += f'<description>{product_description_formatted}</description>' if product_description_formatted else ""
    offer_xml += "</offer>"

    return offer_xml


def form_category_xml(category: dict) -> str:
    """
    Формурует xml на основе данных категории для yandex direct

    Args:
        category (dict): Данные категории

    Returns:
        str: xml сформированной категории
    """

    category_xml = ''

    category_xml += (
            f'<category id="{category["id"]}">'
            f'{category["name"]}'
            f"</category>"
        )
    
    return category_xml


def build_yml(products, categories, generated_at):

    categories_list = []

    xml = '<?xml version="1.0" encoding="UTF-8"?>'

    # Пункт 2: Дата генерации
    xml += f'<yml_catalog date="{generated_at.strftime("%Y-%m-%d %H:%M")}">'
    xml += "<shop>"
    xml += "<name>Test Shop</name>"
    xml += "<company>Test Company</company>"
    xml += "<url>https://example.test</url>"
    xml += '<currencies><currency id="RUB" rate="1"/></currencies>'
    xml += "<categories>"

    # Заменю данный маркер на категории после формирования офферов
    xml += "{ category_replacement }"

    xml += "</categories>"
    xml += "<offers>"


    # Пункт 5: Порядок товаров
    products.sort(key=lambda product: product["id"])

    for product in products:

        category = next(
            category
            for category in categories
            if category["id"] == product["category_id"]
        )

        # Пункт 3: Правила включения товаров
        if (product["is_active"] and category["is_active"] and product["name"]) and float(product["price"]) != 0 and (product["image_url"] and product["image_url"].startswith("http")):
            xml += build_offer_xml(product)
            
            # Пункт 4: Категории
            if category not in categories_list:
                categories_list.append(category)

    xml += "</offers>"
    xml += "</shop>"
    xml += "</yml_catalog>"

    categories_xml = ""

    for category in categories_list:

        categories_xml += form_category_xml(category)
    
    # Заменяю маркет в категориях на актуальные данные, полученные при проверке офферов
    return xml.replace("{ category_replacement }", categories_xml)

if __name__ == "__main__":

    result = build_yml(
        products=PRODUCTS,
        categories=CATEGORIES,
        generated_at=datetime(2026, 6, 18, 12, 0),
    )

    print(format_special_symbols_string(result, reverse=True))

    # Пункт 1: Результат работы (Стандартный парсинг xml)
    print(ET.fromstring(result))

    # Пункт 12: Обработка ошибок  и Пункт 13: Ограничения соблюдены
