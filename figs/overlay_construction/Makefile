DATA_DIR := ../../../PubSub-private/experiments/overlay_construction
TOPICS := 64 1024 16384

OVERLAY_LOGS := $(foreach topic,$(TOPICS),$(wildcard $(DATA_DIR)/log_top_overlay_n*_t$(topic)_*.dat))
INPUTS := $(foreach topic,$(TOPICS),$(wildcard \
    $(DATA_DIR)/log_top_overlay_n*_t$(topic)_*.dat \
    $(DATA_DIR)/log_top_largest_component_n*_t$(topic)_*.dat \
    $(DATA_DIR)/log_top_largest_strong_component_n*_t$(topic)_*.dat \
    $(DATA_DIR)/log_topic_sizes_n*_t$(topic)_*.dat))
SCRIPTS := Makefile plots.gpi ../style.gpi

NETWORKS := $(sort $(foreach log,$(OVERLAY_LOGS),$(patsubst n%,%,$(word 4,$(subst _, ,$(notdir $(log)))))))
PLOTS := overlay_convergence.pdf

.PHONY: all clean

all: $(PLOTS)

overlay_convergence.pdf: $(INPUTS) $(SCRIPTS)
	gnuplot plots.gpi

clean:
	-del /Q overlay_convergence*.pdf
