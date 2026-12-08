# Build the C and C++ programs extracted from a page with
# "python tools/docs.py extract", against a configured and built pjproject:
#
#   cd OUTDIR
#   make -f /path/to/pjproject_docs/tools/examples.mk PJDIR=/path/to/pjproject NAME
#
# where NAME is an extracted file without its extension, e.g. presence-3.

ifndef PJDIR
$(error Set PJDIR to a configured and built pjproject tree)
endif

include $(PJDIR)/build.mak

%: %.cpp
	$(PJ_CXX) -o $@ $< $(PJ_CXXFLAGS) $(PJ_LDXXFLAGS) $(PJ_LDXXLIBS)

%: %.c
	$(PJ_CC) -o $@ $< $(PJ_CFLAGS) $(PJ_LDFLAGS) $(PJ_LDLIBS)
