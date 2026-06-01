from parsers.ruz_parser import RuzParser
from parsers.local_db_loader import LocalDbLoader
from flask import current_app

def get_schedule_loader():
    source = current_app.config['SCHEDULE_SOURCE']
    if source == 'ruz':
        return RuzParser()
    elif source == 'local_db':
        return LocalDbLoader()
    else:
        raise ValueError(f"Unknown schedule source: {source}")
    
