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

# build.mak's flags enable no warnings; a page's code must build without any.
WARN = -Wall

%: %.cpp
	$(PJ_CXX) -o $@ $< $(WARN) $(PJ_CXXFLAGS) $(PJ_LDXXFLAGS) $(PJ_LDXXLIBS)

%: %.c
	$(PJ_CC) -o $@ $< $(WARN) $(PJ_CFLAGS) $(PJ_LDFLAGS) $(PJ_LDLIBS)
