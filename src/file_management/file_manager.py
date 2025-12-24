import os
import datetime
import json
import pickle
import csv
import logging
from typing import List, Optional, Union, Any, Dict
from functools import singledispatchmethod
import pandas as pd
from datasets import Dataset, load_from_disk

logger = logging.getLogger(__name__)


class FileManager:
    def __init__(self, base_dir: Optional[str] = None):
        if not base_dir:
            current_dir = os.getcwd()
            base_dir = os.path.join(current_dir, "Saved")
            os.makedirs(base_dir, exist_ok=True)

        self.base_dir = base_dir

    def create_directory_with_timestamp(self, identifier: Optional[str] = "") -> str:
        """Create directory with a timestamp including date, hour, and minute."""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        if identifier:
            dir_path = f"{self.base_dir}/{timestamp}_{identifier}"
        else:
            dir_path = f"{self.base_dir}/{timestamp}"
        os.makedirs(dir_path, exist_ok=True)
        return dir_path

    def exists(
        self,
        filename: str,
        dir_path: Optional[str] = None,
        data_type: Optional[str] = None,
    ) -> Optional[str]:
        """Check if a file exists in the specified directory."""
        if not dir_path:
            dir_path = self.base_dir

        if data_type == "dataset":
            ds_path = os.path.join(dir_path, filename)
            if os.path.exists(ds_path) and os.path.isdir(ds_path):
                # Hugging Face datasets are directories
                return ds_path

        if data_type:
            file_path = f"{dir_path}/{filename}.{data_type}"
            if os.path.exists(file_path):
                return file_path
        else:
            for ext in [".json", ".jsonl", ".txt", ".csv", ".pkl"]:
                file_path = f"{dir_path}/{filename}{ext}"
                if os.path.exists(file_path):
                    return file_path
        return None

    # ----------------------- SAVE -----------------------

    @singledispatchmethod
    def save(self, data: Any, filename: str, dir_path: Optional[str] = None) -> None:
        """Generic save method that dispatches based on data type."""
        if not dir_path:
            dir_path = self.base_dir
        self._save_pickle(data, filename, dir_path)
        logger.info(f"Saved {type(data).__name__} as pickle: {dir_path}/{filename}.pkl")

    @save.register
    def _(self, data: str, filename: str, dir_path: Optional[str] = None) -> None:
        if not dir_path:
            dir_path = self.base_dir
        self.save_text(data, filename, dir_path)
        logger.info(f"Saved text: {dir_path}/{filename}.txt")

    @save.register
    def _(self, data: dict, filename: str, dir_path: Optional[str] = None) -> None:
        if not dir_path:
            dir_path = self.base_dir
        self.save_json(data, filename, dir_path)
        logger.info(f"Saved JSON: {dir_path}/{filename}.json")

    @save.register
    def _(self, data: list, filename: str, dir_path: Optional[str] = None) -> None:
        if not dir_path:
            dir_path = self.base_dir

        if not data:
            self.save_json(data, filename, dir_path)
            logger.info(f"Saved empty list as JSON: {dir_path}/{filename}.json")
        elif all(isinstance(item, dict) for item in data):
            self.save_jsonl(data, filename, dir_path)
            logger.info(f"Saved list of dicts as JSONL: {dir_path}/{filename}.jsonl")
        elif all(isinstance(item, (str, int, float, bool)) for item in data):
            self._save_csv_simple(data, filename, dir_path)
            logger.info(f"Saved list as CSV: {dir_path}/{filename}.csv")
        else:
            self._save_pickle(data, filename, dir_path)
            logger.info(f"Saved complex list as pickle: {dir_path}/{filename}.pkl")

    @save.register
    def _(self, data: pd.DataFrame, filename: str, dir_path: Optional[str] = None) -> None:
        if not dir_path:
            dir_path = self.base_dir
        save_path = f"{dir_path}/{filename}.csv"
        data.to_csv(save_path, index=False)
        logger.info(f"Saved DataFrame as CSV: {save_path}")

    @save.register
    def _(self, data: set, filename: str, dir_path: Optional[str] = None) -> None:
        if not dir_path:
            dir_path = self.base_dir
        list_data = list(data)
        self.save_json(list_data, filename, dir_path)
        logger.info(f"Saved set as JSON: {dir_path}/{filename}.json")

    @save.register
    def _(self, data: tuple, filename: str, dir_path: Optional[str] = None) -> None:
        if not dir_path:
            dir_path = self.base_dir
        list_data = list(data)
        self.save_json(list_data, filename, dir_path)
        logger.info(f"Saved tuple as JSON: {dir_path}/{filename}.json")

    # NEW: Save Hugging Face Dataset
    @save.register
    def _(self, data: Dataset, filename: str, dir_path: Optional[str] = None) -> None:
        if not dir_path:
            dir_path = self.base_dir

        ds_path = os.path.join(dir_path, filename)
        os.makedirs(ds_path, exist_ok=True)
        data.save_to_disk(ds_path)
        logger.info(f"Saved Hugging Face Dataset to: {ds_path}")

    # ----------------------- LOAD -----------------------

    @singledispatchmethod
    def load(
        self,
        filename: str,
        dir_path: Optional[str] = None,
        data_type: Optional[str] = None,
        can_fail: bool = False,
    ) -> Any:
        """Generic load method for various formats."""
        if not dir_path:
            dir_path = self.base_dir

        if data_type == "dataset":
            ds_path = os.path.join(dir_path, filename)
            if os.path.isdir(ds_path):
                return load_from_disk(ds_path)

        if data_type:
            return self._load_by_type(filename, dir_path, data_type)

        for ext, loader in [
            (".json", self._load_json),
            (".jsonl", self._load_jsonl),
            (".txt", self._load_text),
            (".csv", self._load_csv),
            (".pkl", self._load_pickle),
        ]:
            path = f"{dir_path}/{filename}{ext}"
            if os.path.exists(path):
                return loader(filename, dir_path)

        if can_fail:
            return None
        raise FileNotFoundError(f"No supported file found for {filename}")

    # ----------------------- Helper save/load methods -----------------------

    def save_text(self, text: str, filename: str, dir_path: str) -> None:
        with open(f"{dir_path}/{filename}.txt", "w", encoding="utf-8") as f:
            f.write(text)

    def save_json(self, data: Union[List, Dict], filename: str, dir_path: str) -> None:
        with open(f"{dir_path}/{filename}.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def save_jsonl(self, data: List[Dict], filename: str, dir_path: str) -> None:
        with open(f"{dir_path}/{filename}.jsonl", "w", encoding="utf-8") as f:
            for record in data:
                f.write(json.dumps(record, ensure_ascii=False))
                f.write("\n")

    def _save_pickle(self, data: Any, filename: str, dir_path: str) -> None:
        with open(f"{dir_path}/{filename}.pkl", "wb") as f:
            pickle.dump(data, f)

    def _save_csv_simple(self, data: List, filename: str, dir_path: str) -> None:
        with open(f"{dir_path}/{filename}.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["value"])
            for item in data:
                writer.writerow([item])

    def _load_json(self, filename: str, dir_path: str) -> Union[Dict, List]:
        with open(f"{dir_path}/{filename}.json", "r", encoding="utf-8") as f:
            return json.load(f)

    def _load_jsonl(self, filename: str, dir_path: str) -> List[Dict]:
        records = []
        with open(f"{dir_path}/{filename}.jsonl", "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line))
        return records

    def _load_text(self, filename: str, dir_path: str) -> str:
        with open(f"{dir_path}/{filename}.txt", "r", encoding="utf-8") as f:
            return f.read()

    def _load_csv(self, filename: str, dir_path: str) -> pd.DataFrame:
        return pd.read_csv(f"{dir_path}/{filename}.csv")

    def _load_pickle(self, filename: str, dir_path: str) -> Any:
        with open(f"{dir_path}/{filename}.pkl", "rb") as f:
            return pickle.load(f)

    def _load_by_type(self, filename: str, dir_path: str, data_type: str) -> Any:
        loaders = {
            "json": self._load_json,
            "jsonl": self._load_jsonl,
            "text": self._load_text,
            "csv": self._load_csv,
            "pickle": self._load_pickle,
            "dataframe": self._load_csv,
        }

        if data_type == "dataset":
            ds_path = os.path.join(dir_path, filename)
            return load_from_disk(ds_path)

        if data_type in loaders:
            return loaders[data_type](filename, dir_path)

        raise ValueError(f"Unsupported data type: {data_type}")
