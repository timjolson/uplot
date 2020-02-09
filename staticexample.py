from PyQt5.QtCore import QObject  # fix runtime conflict
import numpy as np
import time
import sys
import pyqtgraph as pg
from uPlot import PlotWidget

# Set debugging to console
from logging import basicConfig, DEBUG, INFO
basicConfig(stream=sys.stdout, level=DEBUG, format='File "%(pathname)s", line %(lineno)d:%(message)s')

###
# Need this for Qt. Alternative to qApp\QApplication
app = pg.mkQApp()
# from PyQt5.Qt import QApplication  # must call to initialize
# from PyQt5.Qt import qApp  # already initialized
# from PyQt5.QtWidgets import qApp  # already initialized

start = time.time()
sx, sy = 6, 7

# t = np.linspace(0.0,10.0,50)
# x = np.exp(t/sx)*(-sx)*np.cos(t)
# y = np.exp(t/sy)*(-sy)*-np.cos(t)
t = [0, 1, 2]
x = [3, 4, 5]
y = [6, 7, 8]
data = {'x':x, 'y':y, 'time':t}
# ###
# # Create method to call regularly to update plot data
# def updater(widget):
#     elapsed = time.time()-start
#
#     if elapsed > 8:
#         widget.setIndependentAxis(None)
#         widget['y'].setLogMode(True, False)
#     if elapsed > 6:
#         widget.setIndependentAxis('time')
#     elif elapsed > 4:
#         widget.sortIndependentAxis(False)
#     elif elapsed > 2:
#         widget.setIndependentAxis('x', sort=True)
#     elif elapsed > 1:
#         widget.hideCurve('x')


###
# Create plot
# `callback` is used to update the plot data, run by a QTimer
# plot = PlotWidget(data={'x':x,'y':y,'time':t}, callback=updater, callback_rate=2, deferred=True)
# plot = PlotWidget(data, record_to_file='./example_data.csv')
plot = PlotWidget(record_to_file='./example_data.csv')
plot.append(data)

plot['y'].setOptions(
    pen={'color':'r', 'width':3, 'style':PlotWidget.linestyles['-..']},
    brush=(200,200,200,50), fillLevel=10.0,
    symbol='x', symbolPen='g', symbolBrush='b',
    name='YY')
plot.sigCurveClicked[str, object].connect(lambda key, curve: print(key, 'named', curve.name(), 'clicked'))
plot.sigPointsClicked.connect(print)
plot.sigPointsClicked[str, object, object].connect(
    lambda key, curve, points:
        print(key, points, [p.pos() for p in points], [p.data() for p in points]))
# plot['x'].setBrush((100,100,100))
# plot['x'].setPen((240,50,50))
# plot['x'].setSymbol('o')
# plot['x'].setSymbolPen(pg.Color(0,200,0))


# plot.QTimer().singleShot(1000, lambda *x: [plot.hideCurve('x'), plot['y'].setBrush((200,0,0,100))])
# plot.QTimer().singleShot(2000, lambda *x: plot.swapAxes())
# plot.QTimer().singleShot(2000, lambda *x: plot.removeLegend())
# plot.QTimer().singleShot(3000, lambda *x: plot.swapAxes())
# plot.QTimer().singleShot(4000, lambda *x: plot.setIndependentAxis('x', sort=True))
# plot.QTimer().singleShot(4000, lambda *x: plot.addLegend())
# plot.QTimer().singleShot(5000, lambda *x: plot.sortIndependentAxis(False))
# plot.QTimer().singleShot(6000, lambda *x: plot.setIndependentAxis('time'))
# plot.QTimer().singleShot(7000, lambda *x: plot['y'].setLogMode(True, False))
# plot.QTimer().singleShot(7000, lambda *x: plot.setLogMode(True, False))

plot.show()
app.exec_()
