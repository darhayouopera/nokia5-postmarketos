# the phone kernel is built without CONFIG_V4L2_CCI_I2C: link the helper into the driver
obj-m := nd1_s5k4h8.o
nd1_s5k4h8-y := s5k4h8.o v4l2-cci.o
ccflags-y := -DCONFIG_V4L2_CCI=1 -DCONFIG_V4L2_CCI_I2C=1
