import json
import os
from os import getenv
import yaml
import dotenv
import yaml
from hydra import compose, initialize
from omegaconf import DictConfig, OmegaConf

dotenv.load_dotenv()


def parse_value(value):
    """
    A helper function that tries to parse a value as an integer, float or boolean.
    If the value cannot be parsed, returns the original value.
    """
    if isinstance(value, str):
        _value = value.strip().lower()
        if _value == "true":
            return True
        elif _value == "false":
            return False
        else:
            try:
                return int(_value)
            except ValueError:
                pass
            try:
                return float(_value)
            except ValueError:
                pass
    return value


def env_resolver(key: str):
    value = getenv(key, None)
    return parse_value(value)


OmegaConf.register_new_resolver("env", env_resolver)


def get_config(module_name: str = None) -> DictConfig:
    with initialize(config_path="../../configs", version_base="1.1"):
        config = compose("app.yaml")
        if module_name:
            module_config = config.get(module_name, {})
            return module_config
        else:
            return config

def get_config_by_file_name(file_name: str, module_name: str = None) -> DictConfig:
    if not file_name.endswith(".yaml"):
        file_name = file_name + ".yaml"
    with initialize(config_path="../../configs", version_base="1.1"):
        config = compose(file_name)
        if module_name:
            module_config = config.get(module_name, {})
            return module_config
        return config

def get_json_config_by_file_name(file_name: str) -> DictConfig:
    if not file_name.endswith(".json"):
        file_name = file_name + ".json"
    config_path = "configs"
    with open(os.path.join(config_path,file_name), "r") as file:
        config = json.load(file)
        return OmegaConf.create(config)
def get_yml_config_by_file_name(file_name: str) -> DictConfig:
    if not file_name.endswith(".yml"):
        file_name = file_name + ".yml"
    config_path = "configs"
    with open(os.path.join(config_path,file_name), "r") as file:
        config = yaml.safe_load(file)
        return OmegaConf.create(config)