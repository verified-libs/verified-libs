# lib_objs: the objects of one wave-2 adapter's image, taken from its library's own line in libs.mk (WAVE2_OBJS += ...),
# so that a source file the library adds is linked by every stress image without a change here. $(call lib_objs,w2_NAME):
# build/w2_NAME.o, then what that line names beside its adapters, in the line's order. A library that is not in the tree
# has no line: its adapter alone, which make then cannot build. Needs BENCH, as libs.mk does.
lib_objs = $(strip $(eval _LIB_LINE := $(shell sed -n 's/^WAVE2_OBJS *+= *\(.*build\/$(1)\.o.*\)/\1/p' $(BENCH)/libs.mk))build/$(1).o $(filter-out build/w2_%,$(_LIB_LINE)))
