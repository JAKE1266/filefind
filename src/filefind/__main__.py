"""支持 ``python -m filefind`` 直接运行。"""

import sys

from filefind.cli import main

if __name__ == "__main__":
    sys.exit(main())
