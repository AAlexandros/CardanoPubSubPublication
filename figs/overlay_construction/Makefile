DATA_DIR := ../../../PubSub-private/experiments/overlay_construction
TOPICS := 64 256 1024 4096 16384

OVERLAY_LOGS := $(wildcard $(DATA_DIR)/log_top_overlay_n*_t64_baseline*.dat)
INPUTS := $(foreach topic,$(TOPICS),$(wildcard \
    $(DATA_DIR)/log_top_overlay_n*_t$(topic)_baseline*.dat \
    $(DATA_DIR)/log_top_largest_component_n*_t$(topic)_baseline*.dat \
    $(DATA_DIR)/log_top_largest_strong_component_n*_t$(topic)_baseline*.dat \
    $(DATA_DIR)/log_topic_sizes_n*_t$(topic)_baseline*.dat))
SCRIPTS := Makefile plots.gpi ../style.gpi

NETWORKS := $(sort $(foreach log,$(OVERLAY_LOGS),$(patsubst n%,%,$(word 4,$(subst _, ,$(notdir $(log)))))))
PLOTS := $(addprefix overlay_convergence_n,$(addsuffix .pdf,$(NETWORKS)))
ifneq ($(filter 262144,$(NETWORKS)),)
PLOTS += overlay_convergence.pdf
endif

.PHONY: all clean

all: $(PLOTS)

overlay_convergence_n%.pdf: $(INPUTS) $(SCRIPTS)
	gnuplot -e "only_network=$*" plots.gpi

overlay_convergence.pdf: overlay_convergence_n262144.pdf
	copy /Y $< $@

clean:
	-del /Q overlay_convergence_n*.pdf
