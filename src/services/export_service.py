import os
import json
import csv
import yaml
import xml.etree.ElementTree as ET
from pathlib import Path
from repositories import Sessions_repository

# Определяем папку out в корне проекта берем полный путь к текущему файлу export_service.py и поднимается на уровень вверх из сервера в src в Data-Cinema
BASE_DIR = Path(__file__).resolve().parent.parent.parent
OUT_DIR = BASE_DIR / "out"

def _dict_to_xml(parent_elem: ET.Element, data: dict):
    """Рекурсивно превращает словарь (включая вложенные) в XML-теги."""
    for key, value in data.items():
        child = ET.SubElement(parent_elem, str(key))
        if isinstance(value, dict):
            _dict_to_xml(child, value)
        else:
            child.text = str(value)

def _flatten_dict(data: dict, parent_key: str = '', sep: str = '_') -> dict:
    """Делает вложенный словарь плоским для записи в CSV."""
    items = []
    for k, v in data.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(_flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)

def export_all_formats():
    """Выгружает данные из базы данных и создает 4 файла в папке out."""
    # 1. Автоматически создаем папку out, если её нет
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    
    # 2. Получаем данные из репозитория
    data = Sessions_repository.get_all_for_export()
    
    # 3. Сохранение в JSON
    json_path = OUT_DIR / "data.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
        
    # 4. Сохранение в YAML
    yaml_path = OUT_DIR / "data.yaml"
    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True, sort_keys=False)
        
    # 5. Сохранение в XML
    xml_path = OUT_DIR / "data.xml"
    root = ET.Element("sessions")
    for item in data:
        session_elem = ET.SubElement(root, "session")
        _dict_to_xml(session_elem, item)
    
    tree = ET.ElementTree(root)
    # Красивые отступы для XML (доступно в Python 3.9+)
    ET.indent(tree, space="    ", level=0)
    tree.write(xml_path, encoding="utf-8", xml_declaration=True)
    
    # 6. Сохранение в CSV
    csv_path = OUT_DIR / "data.csv"
    if data:
        flat_data = [_flatten_dict(item) for item in data]
        headers = flat_data[0].keys()
        with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=headers, delimiter=";")
            writer.writeheader()
            writer.writerows(flat_data)
            
    return str(OUT_DIR)
