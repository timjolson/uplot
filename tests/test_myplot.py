from generalUtils.myplot import MyplotWidget
import time
import numpy as np
import logging


# this example will also test the saving/loading features
save_file = 'logs/myplot/advanced_myplot.stream.log'    # file to save to automatically
backup_file = 'logs/myplot/backup.stream.log'  # file to save to specifically
second_file = 'logs/myplot/2nd.stream.log'     # another file to save to

start, y, z = time.time(), 7, 6

myplotObj = MyplotWidget(
    title='Recording Data Set', xlabel='Elapsed', ylabel='Val',
    curves={'x':'w4l','y':'r3.','z':'b3-.'}, timespan=6,
    setY=[-4,4], refresh_ms=1000/10, x_axis='x',
    load_file=save_file,  # record to this file while running
    objectName='test'
    )

# using inline_show as condition for while will update until the window is closed
while myplotObj.inline_show():
    now = time.time()
    elapsed = now - start

    # add data point to myplotObj
    myplotObj.add_point(
            {
                'x':now,
                'y':np.exp(-elapsed/y)*y*np.cos(elapsed),
                'z':np.exp(-elapsed/z)*z*np.sin(elapsed)
            }
        )

    # some aspects of plot can be manipulated while running
    if elapsed>6:
        myplotObj.xlabel='new x'
        myplotObj.ylabel='new y'
        myplotObj.title='new title'
        myplotObj.setY(-2,2)

    time.sleep(0.015)  # simulate other things happening

# if myplot has already been recording, save_to_file makes a backup
myplotObj.save_to_file(backup_file)


# now we'll load from the save_file on construction
myplotObj = MyplotWidget(
    title='Loading and Adding to Data Set', xlabel='Elapsed', ylabel='Val',
    curves={'x':'w4l','y':'r3.','z':'b3-.'}, timespan=6,
    refresh_ms=1000/25, x_axis='x',
    load_file=save_file,
    )

start = time.time()
# display the loaded data
while myplotObj.inline_show():
    now = time.time()
    elapsed = now - start

    # add data point to myplotObj
    myplotObj.add_point((now, 2*np.cos(elapsed), 1*np.sin(elapsed)))

    time.sleep(0.015)  # simulate other things happening

# now we'll load from the save_file after
myplotObj = MyplotWidget(
    title='Only Displaying Data Set', xlabel='Elapsed', ylabel='Val',
    curves={'x':'w4l','y':'r3.','z':'b3-.'}, timespan=6,
    refresh_ms=1000/10, x_axis='x',
    )
myplotObj.load_from_file(backup_file) # === save_file
myplotObj.load_from_file(second_file)

# display the loaded data
myplotObj.show()
