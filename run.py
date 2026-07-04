import platform
import os
from collections import namedtuple

# Disable SQLAlchemy C-extensions to prevent hanging on Windows during import
os.environ['DISABLE_SQLALCHEMY_CEXT'] = '1'

# Windows WMI service freeze workaround for Python 3.12+
# The WMI service can hang on some machines, freezing platform.uname() imports
_uname = namedtuple('uname_result', ['system', 'node', 'release', 'version', 'machine', 'processor'])
platform.uname = lambda: _uname('Windows', 'DESKTOP', '10', '10.0.19041', 'AMD64', 'AMD64 Family')
platform.machine = lambda: 'AMD64'
platform.architecture = lambda: ('64bit', 'WindowsPE')
platform.win32_ver = lambda *args, **kwargs: ('10', '10.0.19041', 'SP0', 'Multiprocessor Free')

from app import create_app
from app.models import db

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        # Create all tables on startup if they don't exist
        db.create_all()
    app.run(debug=True, port=5000)

