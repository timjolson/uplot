from PyQt5.QtCore import QObject  # fix runtime conflict
import numpy as np
import time
import sys
import pyqtgraph as pg
from uPlot import PlotWidget

# Set debugging to console
from logging import basicConfig, DEBUG, INFO
basicConfig(stream=sys.stdout, level=DEBUG)

###
# Need this for Qt. Alternative to qApp\QApplication
app = pg.mkQApp()
# from PyQt5.Qt import QApplication  # must call to initialize
# from PyQt5.Qt import qApp  # already initialized
# from PyQt5.QtWidgets import qApp  # already initialized

start = time.time()
sx, sy = 6, 7

t = np.linspace(0.0,20.0,50)
x = np.exp(t/sx)*(-sx)*np.cos(t)
y = np.exp(t/sy)*(-sy)*-np.cos(t)
data = {'x':x, 'y':y, 'time':t}

# plot = PlotWidget(data)
plot = pg.PlotWidget(x=t, y=y)
plotItem = plot.plotItem
plotDataItem = plotItem.items[0]
plotCurveItem = plotDataItem.curve
# plotCurveItem.setData(pen='r', symbol='o', symbolPen='g', symbolBrush='b', name='YY')
plotDataItem.setData(pen='r', symbol='o', symbolPen='g', symbolBrush='b', name='YY')
plotDataItem.updateItems()


plot.show()
app.exec_()
