import logging
import pyqtgraph as pg
from datastream import DataStream
from qt_utils.colors import colorList
from pyqtgraph.Qt import QtCore
from PyQt5 import QtWidgets

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


class PlotWidget(pg.PlotWidget):
    linestyles = {
        'l': QtCore.Qt.SolidLine,
        '-': QtCore.Qt.DashLine,
        '.': QtCore.Qt.DotLine,
        '-.': QtCore.Qt.DashDotLine,
        '-..': QtCore.Qt.DashDotDotLine,
    }

    from pyqtgraph.graphicsItems.ScatterPlotItem import Symbols as symbols

    defaultArgs = {'record_to_file':None, 'pause_recording':None,
                   'callback':None, 'callback_rate':20, 'objectName':'livePlot',
                   'deferred':False, 'legend':True}

    sigCurveClicked = QtCore.pyqtSignal([object], [str, object], [str])
    sigPointsClicked = QtCore.pyqtSignal([object], [str, object, object])

    @classmethod
    def popArgs(cls, kwargs):
        """Pop out kwargs for __init__.

        :param kwargs: dict to remove arguments from
        :return: dict of args to pass to __init__
        """
        args = {}
        for k, v in cls.defaultArgs.items():
            args[k] = kwargs.pop(k, cls.defaultArgs[k])
        return args

    def __init__(self, data=None, parent=None, **kwargs):
        if isinstance(data, QtCore.QObject):
            if parent is not None:
                raise TypeError(f"data is wrong type {type(data)}")
            parent = data
            data = None

        kw = self.popArgs(kwargs)
        pg.PlotWidget.__init__(self, parent, **kwargs)
        # objectName not passed upward by PlotWidget
        self.setObjectName(kw['objectName'])
        self.plotItem.hideButtons()

        self._independent_axis = None
        self._detect_indep = True
        self._sort_independent = False
        self._swap_axes = False
        self._deferred = kw['deferred']

        self.curves = dict()
        self._hiddenCurves = dict()

        self.logger = logging.getLogger(
            f"{__name__}.{type(self).__name__}:{self.objectName()}")
        self.logger.addHandler(logging.NullHandler())

        self.datastream = DataStream(data, record_to_file=kw['record_to_file'],
                                     pause=kw['pause_recording'])

        self.logger.debug(self.datastream)

        self._update_flag = False
        if data:
            self._makeCurves()

        legend = kw['legend']
        if legend is True:
            self.addLegend()

        self.sigCurveClicked[str, object].connect(lambda s, o: self.sigCurveClicked[str].emit(s))
        self.sigCurveClicked[str, object].connect(lambda s, o: self.sigCurveClicked[object].emit(o))
        self.sigPointsClicked[str, object, object].connect(lambda s, c, p: self.sigPointsClicked[object].emit(p))

        self.callbackTimer = pg.QtCore.QTimer()
        self.callback = None
        self.setCallback(kw['callback'], kw['callback_rate'])

    def append(self, *point, **kwargs):
        # self.logger.debug(f"append {point, kwargs}")
        self.datastream.append(*point, **kwargs)
        self.logger.debug(f'append() {self.datastream[:,-1]}')

        if not self.curves:
            # handle not having plotDataItem(s) made yet
            self._makeCurves()
            if self._detect_indep is True:
                # auto-detect independent axis
                ax = scan_for_indep(self.datastream.keys())
                self.logger.debug(f"append() independent_axis={str(ax)}")
                self.setIndependentAxis(ax)
        else:
            self._update_flag = True
            if self._deferred is False:
                self._reCalc()

    def swapAxes(self, swap=None):
        if swap is None:
            swap = not self._swap_axes
        if swap == self._swap_axes:
            return
        self._swap_axes = swap
        self._setAxisLabels(swap)
        self._reCalc()

    def _setAxisLabels(self, swap):
        axis = self._independent_axis

        bottom, left = axis, None
        if swap is True:
            bottom, left = left, bottom

        self.setLabel('left', left)
        self.setLabel('bottom', bottom)
        self.showLabel('left', left is not None)
        self.showLabel('bottom', bottom is not None)

    def sortIndependentAxis(self, sort=True):
        if sort != self._sort_independent:
            self._sort_independent = sort
            if self.curves:
                self._reCalc()

    def setIndependentAxis(self, axis, sort=True):
        self.logger.debug(f"setIndependentAxis({axis})")
        self._detect_indep = False

        if axis == self._independent_axis:
            return

        # update attribute
        old_indep = self._independent_axis
        self._independent_axis = axis

        self._setAxisLabels(self._swap_axes)

        if not self.curves:
            self.logger.debug("setIndependentAxis() no previous points")
            return

        # swap visibility
        if axis is not None:
            self.hideCurve(axis)
        if old_indep is not None:
            self.showCurve(old_indep)

        if axis is None:
            self._reCalc()
        else:
            self.sortIndependentAxis(sort)

    def setCallback(self, callback, freq=None):
        if callback is None:
            self.callbackTimer.stop()
            self.callbackTimer = pg.QtCore.QTimer()
            self.logger.debug('removed callback')
        else:
            freq = freq or self.defaultArgs['callback_rate']
            if self.callback is not None:
                self.setCallback(None)  # remove old callback
            self.callbackTimer.timeout.connect(lambda: callback(self))
            self.callbackTimer.start(1000 / freq)
            self.logger.debug(('started callback', 1000 / freq, 'ms', '@', freq, 'Hz'))
        self.callback = callback

    def removeLegend(self):
        self.logger.debug("removeLegend()")
        if self.plotItem.legend is not None:
            # clear legend
            old_legend = self.plotItem.legend
            old_legend.scene().removeItem(old_legend)
            old_legend = None
            del old_legend
            self.plotItem.legend = None

    def addLegend(self, size=None, offset=(10, 10)):
        self.logger.debug(f"addLegend({size},{offset})")
        if self.plotItem.legend is None:
            legend = self.plotItem.addLegend(size, offset)
            for k, c in sorted(self.curves.items()):
                if k == self._independent_axis:
                    continue
                legend.addItem(c, c.name())
                self.logger.debug(f"addLegend() adding {k}")
            return legend
        return self.plotItem.legend

    def hideCurve(self, curve):
        self.logger.debug(f"hideCurve({curve})")
        if curve in self.curves:
            self.curves[curve].hide()
            if self.plotItem.legend is not None:
                self.plotItem.legend.removeItem(curve)
            self._hiddenCurves[curve] = self.curves.pop(curve)
        elif curve in self._hiddenCurves:
            pass
        elif self.curves:  # we have curves, but this isn't one
            raise ValueError(f"Curve '{curve}' not in plot")
        else:
            # we don't have curves yet
            self._hiddenCurves[curve] = None

    def showCurve(self, curve):
        self.logger.debug(f"showCurve({curve})")
        if curve in self.curves:
            pass
        elif curve in self._hiddenCurves:
            c = self._hiddenCurves.pop(curve)
            # if c is None:
            #     return
            self.curves[curve] = c
            c.show()
            if self.plotItem.legend is not None:
                self._rebuildLegend()
        elif self.curves:  # we have curves, but this isn't one
            raise ValueError(f"Curve '{curve}' not in plot")
        else:
            # we don't have curves yet
            pass

    def _reCalc(self):
        self.logger.debug("_reCalc()")

        # TODO: deal with deferred updates
        if self._deferred and not self._update_flag:
            return

        # setup for swapped plot axes
        if self._swap_axes is True:
            output_axis = 'x'
            input_axis = 'y'
        else:
            output_axis = 'y'
            input_axis = 'x'

        self.logger.debug(f"_reCalc() output_axis={output_axis}, input_axis={input_axis}")
        self.logger.debug(f"_reCalc() _independent_axis={self._independent_axis}")

        ###
        # Collect which curves will be processed
        shown_curves = self.curves.copy()
        for k in self._hiddenCurves:
            shown_curves.pop(k, None)
        shown_curves.pop(self._independent_axis, None)

        ###
        # Sort data and _reCalc it with new indep. axis

        # sort by index (no sorting)
        if self._independent_axis is None:
            self.logger.debug("_reCalc() NO SORT \\ INDEX")
            for k, c in shown_curves.items():
                self.logger.debug(f"_reCalc() adding {k}")
                c.setData(**{input_axis:list(range(self.datastream.shape[1])), output_axis:self.datastream[k]})

        # sorting specified
        else:
            indep_index = list(self.datastream.keys()).index(self._independent_axis)
            # self.logger.debug(f"_reCalc() indep_index {indep_index}")

            # sort by the independent axis
            if self._sort_independent is True:
                self.logger.debug("_reCalc() SORT INDEPENDENT")

                sarray = self.datastream[indep_index].argsort(kind='mergesort')  # TODO: change to 'stable' sort with numpy 1.17
                # self.logger.debug(f"_reCalc() sarray={sarray}")
                sdata = self.datastream.points[:,sarray]
                # self.logger.debug(f"_reCalc() sdata={sdata}")

                keys = list(self.datastream.keys())
                for k, c in shown_curves.items():
                    dep_index = keys.index(k)
                    # self.logger.debug(f"_reCalc() adding {k}")
                    c.setData(**{output_axis: sdata[dep_index], input_axis: sdata[indep_index]})

            # don't sort the independent axis
            else:
                self.logger.debug("_reCalc() DO NOT SORT INDEPENDENT")
                for k, c in shown_curves.items():
                    # self.logger.debug(f"_reCalc() adding {k}")
                    c.setData(**{output_axis: self.datastream[k], input_axis: self.datastream[indep_index]})

        # for c in self.curves.values():
        #     if c not in self.plotItem.items:
        #         self.plotItem.addItem(c)  # params=?, ignoreBounds=?, skipAverage=?, pen/size/etc=?, data=? custom scatter data
        self.replot()

    def setDeferredUpdates(self, deferred=True):
        self._deferred = deferred
        if deferred is False:
            self._reCalc()

    def _rebuildLegend(self):
        self.logger.debug("_rebuildLegend()")
        old_legend = self.plotItem.legend
        if old_legend is None:
            return

        vis = old_legend.isVisible()
        size, offset = old_legend.size, old_legend.offset
        self.logger.debug(f"_rebuildLegend() vis={vis}, size={size}, offset={offset}")

        self.removeLegend()
        legend = self.addLegend(size, offset)
        legend.setVisible(vis)

    # def setCurveData(self, *data, **kwargs):
    #     self.logger.debug(f"setCurveData() {data, kwargs}")
    #     if data and kwargs:
    #         raise NotImplementedError('data and kwargs provided')
    #     if data and len(data) == 1:
    #         data = data[0]
    #     elif kwargs:
    #         data = kwargs
    #
    #     if not isinstance(data, DataStream):
    #         self.logger.debug("setCurveData() not a DataStream")
    #         data, _ = self.datastream._process_data(data)
    #
    #     if self._independent_axis is not None:
    #         self.logger.debug(f"setCurveData() _independent_axis={self._independent_axis}")
    #         xx = data.pop(self._independent_axis)
    #         if self._sort_independent is True:
    #             self.logger.debug(f"setCurveData() {data, kwargs}")
    #             yy = []
    #             labels = []
    #             for k, v in data.items():
    #                 labels.append(k)
    #                 yy.append(v)
    #             xx, yy = sorted(zip(xx, *yy), key=lambda V: V[0])
    #             data = {k: V for k, V in zip(labels, yy)}
    #             data.update({self._independent_axis: xx})
    #         else:
    #             cc = self.plotItem.curves
    #
    #     self._update_flag = True

    # def update(self, *args):
    #     self.logger.debug(f"update() ==== {self._update_flag}")
    #     if self._update_flag is True:
    #         self._reCalc()
    #     super().update(*args)

    def _makeCurves(self):
        self.logger.debug("_makeCurves()")
        for k in self.datastream.keys():
            self.logger.debug(f"_makeCurves() plotItem.plot {str(k)}")
            c = self.plotItem.plot(self.datastream[k], name=k)
            c.curve.setClickable(True)
            c.sigClicked.connect(lambda curve: self.sigCurveClicked[str, object].emit(key_from_value(self.curves, curve), curve))
            c.sigPointsClicked.connect(lambda curve, points: self.sigPointsClicked[str, object, object].emit(key_from_value(self.curves, curve), curve, points))
            c.sigPlotChanged.connect(self._rebuildLegend)  # TODO: see how much waste there is here
            self.curves.update({k: c})
            if k in self._hiddenCurves:
                self.hideCurve(k)
                self.logger.debug(f"_makeCurves() retro hide {str(k)}")

        if self._independent_axis is not None:
            self.hideCurve(self._independent_axis)

        self.logger.debug(f"_makeCurves() -> {self.curves}")
        self._reCalc()

    def curve(self, curve):
        try:
            return self.curves[curve]
        except KeyError:
            pass
        try:
            return self._hiddenCurves[curve]
        except KeyError:
            raise KeyError(f"Curve `{curve}` is not tracked")

    @staticmethod
    def QTimer(*args, **kwargs):
        return pg.QtCore.QTimer(*args, **kwargs)

    def __getitem__(self, item):
        return self.curve(item)


def key_from_value(dict, value):
    for k, v in dict.items():
        if v is value:
            return k
    for k, v in dict.items():
        if v == value:
            return k
    raise KeyError(f"Value `{value}` is not in dict")


def scan_for_indep(items):
    kk = {k: k for k in items}
    return kk.pop('x', None) or kk.pop('X', None) or kk.pop('t', None) or \
         kk.pop('time', None) or kk.pop('TIME', None) or \
         kk.pop('Time', None) or kk.pop('Time', None) or None


def setOptions(self, **kargs):
    """
    Set PlotDataItem options.
    See :func:`__init__() <pyqtgraph.PlotDataItem.__init__>` for details; it accepts the same arguments.
    """
    if 'name' in kargs:
        self.opts['name'] = kargs['name']
    if 'connect' in kargs:
        self.opts['connect'] = kargs['connect']

    if 'symbol' not in kargs and ('symbolPen' in kargs or 'symbolBrush' in kargs or 'symbolSize' in kargs):
        kargs['symbol'] = 'o'

    if 'brush' in kargs:
        kargs['fillBrush'] = kargs['brush']

    for k in list(self.opts.keys()):
        if k in kargs:
            self.opts[k] = kargs[k]

    self.updateItems()
    self.sigPlotChanged.emit(self)
setattr(pg.PlotDataItem, 'setOptions', setOptions)
