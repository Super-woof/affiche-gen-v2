import os, json
import logging, sys

def setup_logger():
    log_dir = os.path.join(os.getenv('APPDATA', ''), 'affiches Gen')
    
    # If log_dir is not set, log only to console
    if not log_dir:
        logging.basicConfig(level=logging.INFO)
        return
    
    # Create log directory if it doesn't exist
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    log_file = os.path.join(log_dir, 'Affiche_gen.log')
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Create file handler in 'w' mode to overwrite the log file
    file_handler = logging.FileHandler(log_file, mode='w')
    file_handler.setLevel(logging.INFO)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)

    # Create formatter and add it to the handlers
    formatter = logging.Formatter('%(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add the handlers to the logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # # Log 100 lines of '=' for both file and console handlers
    # for a in range(0, 100):
    #     logger.info(f"{'=' * 100}")

    return logger

def load_config_json() -> list[dict]:
    if not os.path.exists(os.path.join(os.getenv('APPDATA'), 'affiches Gen')):
        os.makedirs(os.path.join(os.getenv('APPDATA'), 'affiches Gen'))
    if not os.path.exists(os.path.join(os.getenv('APPDATA'), 'affiches Gen', 'config.json')):
        
        with open(os.path.join(os.getenv('APPDATA'), 'affiches Gen', 'config.json'), 'w') as f:
            pass
        return []

    with open(os.path.join(os.getenv('APPDATA'), 'affiches Gen', 'config.json'), 'r') as f:
        try:
            return json.load(f)
        except:
            return []
    
def get_config_names(type: str) -> list:
    config = load_config_json()
    return [c["name"] for c in list((filter(lambda c : c["type"] == type, config)))]

def get_config(type: str, name: str) -> dict:
    config = load_config_json()
    try:
        return list(filter(lambda c : c["type"] == type and c['name'] == name, config))[0]
    except:
        return {}

def delete_config_json(name: str, type: str):
    config = load_config_json()
    config = list(filter(lambda c : c["type"] != type or c["name"] != name, config))
    with open(os.path.join(os.getenv('APPDATA'), 'affiches Gen', 'config.json'), 'w') as f:
        json.dump(config, f, indent=4)

def save_config_json(config: dict):
    inFileConfig = load_config_json()
    try:
        inFileConfig = list(filter(lambda c : c["type"] != config["type"] or c["name"] != config["name"], inFileConfig))
    except Exception as e:
        print(e)
    inFileConfig.append(config)

    with open(os.path.join(os.getenv('APPDATA'), 'affiches Gen', 'config.json'), 'w') as f:
        json.dump(inFileConfig, f, indent=4)
