"""Matplotlib backend for execute_code: ``plt.show()`` saves the open figures as PNG files and closes them.

There is no screen to show them on. Selected by ``MPLBACKEND=module://yield_mpl_backend`` with this folder on
``PYTHONPATH`` (see router.py and start_dashboard.sh). plugins/yield/code_images.py then shows the files in the chat.
"""
import time
from pathlib import Path

from matplotlib._pylab_helpers import Gcf
from matplotlib.backend_bases import FigureManagerBase
from matplotlib.backends.backend_agg import FigureCanvasAgg

OUTPUT_DIRNAME = "outputs"


class FigureManager(FigureManagerBase):
    def show(self):
        folder = Path.cwd() / OUTPUT_DIRNAME
        folder.mkdir(exist_ok=True)
        path = folder / f"figure_{time.time_ns()}_{self.num}.png"
        self.canvas.figure.savefig(path, format="png")
        Gcf.destroy(self)
        print(f"Figure saved: {path}")

    @classmethod
    def pyplot_show(cls, *, block=None):
        for manager in Gcf.get_all_fig_managers():
            manager.show()


class FigureCanvas(FigureCanvasAgg):
    manager_class = FigureManager
