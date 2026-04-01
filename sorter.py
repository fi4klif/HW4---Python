import asyncio
import argparse
import logging
import shutil
from pathlib import Path

# Налаштування логування
logging.basicConfig(level=logging.ERROR, format='%(asctime)s - %(levelname)s - %(message)s')

async def read_folder(source_path: Path, output_path: Path):
    """
    Асинхронно читає всі файли у вихідній папці та її підпапках рекурсивно.
    Для кожного файлу викликає copy_file.
    """
    tasks = []
    await collect_files(source_path, tasks, output_path)
    await asyncio.gather(*tasks)

async def collect_files(path: Path, tasks, output_path: Path):
    """
    Рекурсивно збирає файли та створює задачі для копіювання.
    """
    try:
        items = await asyncio.to_thread(list, path.iterdir())
        for item in items:
            if item.is_file():
                task = asyncio.create_task(copy_file(item, output_path))
                tasks.append(task)
            elif item.is_dir():
                await collect_files(item, tasks, output_path)
    except PermissionError as e:
        logging.error(f"Permission denied for {path}: {e}")
    except Exception as e:
        logging.error(f"Error reading {path}: {e}")

async def copy_file(file_path: Path, output_path: Path):
    """
    Копіює файл у відповідну підпапку у output_path на основі розширення.
    """
    try:
        suffixes = file_path.suffixes
        if not suffixes:
            suffix = 'no_extension'
        else:
            suffix = ''.join(suffixes).lower()[1:]  # Видаляємо початкову крапку
        
        dest_dir = output_path / suffix
        await asyncio.to_thread(dest_dir.mkdir, parents=True, exist_ok=True)
        
        dest_file = dest_dir / file_path.name
        await asyncio.to_thread(shutil.copy2, file_path, dest_file)
    except Exception as e:
        logging.error(f"Error copying {file_path} to {output_path}: {e}")

def main():
    parser = argparse.ArgumentParser(description='Sort files by extension asynchronously.')
    parser.add_argument('source', type=str, help='Source folder path')
    parser.add_argument('output', type=str, help='Output folder path')
    
    args = parser.parse_args()
    
    source_path = Path(args.source)
    output_path = Path(args.output)
    
    if not source_path.exists() or not source_path.is_dir():
        print(f"Error: Source folder '{source_path}' does not exist or is not a directory.")
        return
    
    output_path.mkdir(parents=True, exist_ok=True)
    
    asyncio.run(read_folder(source_path, output_path))

if __name__ == '__main__':
    main()