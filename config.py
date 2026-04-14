import os
import yaml

_config = None


def load_config():
    global _config
    
    if _config is not None:
        return _config
    
    config_path = os.path.join(os.path.dirname(__file__), 'config.yaml')
    
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            _config = yaml.safe_load(f)
    else:
        _config = {
            'database': {
                'type': 'sqlite',
                'path': 'metal_prices.db'
            },
            'metals': {
                'refresh_interval_minutes': 30,
                'market_open': '09:00',
                'mid_day': '12:30',
                'market_close': '17:00'
            },
            'dashboard': {
                'title': 'Scrap Metal Intelligence',
                'default_days': 90,
                'auto_refresh': False
            }
        }
    
    return _config


def get_config():
    return load_config()


def get_database_config():
    config = load_config()
    return config.get('database', {})


def get_metals_config():
    config = load_config()
    return config.get('metals', {})


def get_dashboard_config():
    config = load_config()
    return config.get('dashboard', {})


def get_metals() -> dict:
    config = load_config()
    return config.get('metals', {}).get('tickers', {
        "Copper": "HG.F",
        "Aluminum": "AL.F",
        "Steel HRC": "HRC.F"
    })


def save_metals(metals_dict: dict) -> None:
    config = load_config()
    config['metals']['tickers'] = metals_dict
    
    import yaml
    import os
    config_path = os.path.join(os.path.dirname(__file__), 'config.yaml')
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)


def add_ticker(name: str, symbol: str) -> bool:
    metals = get_metals()
    if name in metals or symbol in metals.values():
        return False
    metals[name] = symbol
    save_metals(metals)
    return True


def remove_ticker(name: str) -> bool:
    metals = get_metals()
    if name not in metals:
        return False
    del metals[name]
    save_metals(metals)
    return True
