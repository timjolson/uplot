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

###
# plotting constants
start = time.time()
y = 6  # scale
z = 7  # scale


###
# Create method to call regularly to update plot data
def updater(widget):
    elapsed = time.time()-start

    # point can be many formats, check `DataStream` help
    point = elapsed, np.exp(-elapsed/y)*(-y)*np.cos(elapsed), np.exp(-elapsed/y)*y*np.sin(elapsed), elapsed-1.0
    widget.addPoints(point)

    # hide curve `a` after some time
    if elapsed > 4:
        widget.hideCurve('a')

###
# Create plot
# `callback` is used to update the plot data, run by a QTimer
plot = PlotWidget(callback=updater, callback_rate=3)

# Set `callback` by keyword or using .setCallback
# plot = PlotWidget()
# plot.setCallback(updater, 5)

###
# Set which data values are the independent data (all others considered dependent)
# If not specified, PlotWidget will try to auto-detect independent axis name
# plot.setIndependentAxis('x')  # set to specific curve
plot.setIndependentAxis(None)  # independent data = order\index of points

###
# Set all data to be sorted by the independent values
plot.sortIndependentAxis()  # enable sorting
# plot.sortIndependentAxis(True)  # enable sorting
# plot.sortIndependentAxis(False)  # disable sorting

###
# Switch independent data between x\y axis
# plot.swapAxes()  # toggle
# plot.swapAxes(True)  # independent data on y-axis
# plot.swapAxes(False)  # independent data on x-axis (default)

###
# Legend control
plot.addLegend()
# plot.removeLegend()

###
# Show/Hide curves
# plot.hideCurve('a')
# plot.showCurve('a')


plot.show()
app.exec_()
