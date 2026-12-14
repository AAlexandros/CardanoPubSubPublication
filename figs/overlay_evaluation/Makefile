TOPICS := 1030 2072 4191 8575 17952
DATA := $(foreach topic,$(TOPICS),\
    dissemination_ring_n$(topic).tsv dissemination_gossipsub_n$(topic).tsv \
    hops_ring_n$(topic).tsv hops_gossipsub_n$(topic).tsv)
MESSAGE_LOGS := $(wildcard message_number_dissemination_ring_n*.tsv message_number_dissemination_gossipsub_n*.tsv)
SUMMARY := dissemination_summary_no_churn.tsv
PLOTS := dissemination_latency_no_churn.pdf dissemination_hops_no_churn.pdf
MESSAGE_PLOT := dissemination_message_complexity_no_churn.pdf

.PHONY: all clean

all: $(PLOTS) $(MESSAGE_PLOT)

$(SUMMARY): $(DATA) summarize.py
	python summarize.py

$(PLOTS): $(SUMMARY) plots.gpi ../style.gpi
	gnuplot plots.gpi

$(MESSAGE_PLOT): $(MESSAGE_LOGS) message_complexity.gpi ../style.gpi
	gnuplot message_complexity.gpi

clean:
	-del /Q $(PLOTS) $(MESSAGE_PLOT) dissemination_latency_hops_no_churn.pdf $(SUMMARY)
