"""Summarize no-churn dissemination logs for the Gnuplot figure."""

import csv
import statistics
from pathlib import Path


HERE = Path(__file__).resolve().parent
TOPIC_SIZES = (1030, 2072, 4191, 8575, 17952)
EVENT_COUNT = 100
PUBLICATION_INTERVAL_MS = 10_000
OUTPUT = HERE / "dissemination_summary_no_churn.tsv"


def read_latency_samples(path, topic_size):
    """Return full-receipt latency for each event, relative to its publication."""
    with path.open(newline="", encoding="utf-8") as source:
        rows = csv.reader(source, delimiter="\t")
        header = next(rows)
        header[0] = header[0].lstrip("#")
        expected_columns = [
            "milliseconds",
            "number_of_messages",
            "nodes_received_all_messages",
            *(f"msg_{event}" for event in range(1, EVENT_COUNT + 1)),
        ]
        if header != expected_columns:
            raise ValueError(f"Unexpected dissemination columns in {path.name}")

        latencies = [None] * EVENT_COUNT
        for line_number, row in enumerate(rows, start=2):
            if len(row) != len(header):
                raise ValueError(f"Wrong column count in {path.name}:{line_number}")
            timestamp = int(row[0])
            if int(row[1]) != topic_size:
                raise ValueError(f"Unexpected topic size in {path.name}:{line_number}")

            for event, value in enumerate(row[3:]):
                if latencies[event] is None and int(value) >= topic_size:
                    latency = timestamp - event * PUBLICATION_INTERVAL_MS
                    if latency < 0:
                        raise ValueError(f"Negative latency for event {event + 1} in {path.name}")
                    latencies[event] = latency

    missing = [event + 1 for event, value in enumerate(latencies) if value is None]
    if missing:
        raise ValueError(f"No full-receipt time for events {missing} in {path.name}")
    return latencies


def read_hop_mean(path):
    """Calculate the mean from hop frequencies, excluding hop zero if present."""
    weighted_hops = 0
    receivers = 0

    with path.open(newline="", encoding="utf-8") as source:
        rows = csv.reader(source, delimiter="\t")
        header = next(rows)
        header[0] = header[0].lstrip("#")
        if header[:2] != ["event", "expected_arrivals"]:
            raise ValueError(f"Unexpected hop columns in {path.name}")

        hop_numbers = []
        for name in header[2:]:
            if not name.startswith("hop"):
                raise ValueError(f"Unexpected hop column {name!r} in {path.name}")
            hop_numbers.append(int(name[3:]))
        if not hop_numbers:
            raise ValueError(f"No hop histogram columns in {path.name}")

        event_count = 0
        for line_number, row in enumerate(rows, start=2):
            if len(row) != len(header):
                raise ValueError(f"Wrong column count in {path.name}:{line_number}")
            event_count += 1
            if int(row[0]) != event_count:
                raise ValueError(f"Unexpected event order in {path.name}:{line_number}")

            expected_arrivals = int(row[1])
            observed_arrivals = 0
            for hop, raw_count in zip(hop_numbers, row[2:]):
                count = int(raw_count)
                if count < 0:
                    raise ValueError(f"Negative hop count in {path.name}:{line_number}")
                if hop > 0:
                    observed_arrivals += count
                    weighted_hops += hop * count
                    receivers += count
            if observed_arrivals != expected_arrivals:
                raise ValueError(f"Hop frequencies do not match expected arrivals in {path.name}:{line_number}")

    if event_count != EVENT_COUNT or receivers == 0:
        raise ValueError(f"Expected {EVENT_COUNT} hop events with receivers in {path.name}")
    return weighted_hops / receivers


def summarize_latency(path, topic_size):
    samples = read_latency_samples(path, topic_size)
    return statistics.fmean(samples), statistics.pstdev(samples)


def main():
    """Write one row per topic size, ready for the plotting script."""
    with OUTPUT.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.writer(destination, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "#topic_size",
                "our_latency_mean_ms",
                "our_latency_sd_ms",
                "gossipsub_latency_mean_ms",
                "gossipsub_latency_sd_ms",
                "our_hops_mean",
                "gossipsub_hops_mean",
            ]
        )

        for topic_size in TOPIC_SIZES:
            our_latency = summarize_latency(
                HERE / f"dissemination_ring_n{topic_size}.tsv", topic_size
            )
            gossip_latency = summarize_latency(
                HERE / f"dissemination_gossipsub_n{topic_size}.tsv", topic_size
            )
            our_hops = read_hop_mean(HERE / f"hops_ring_n{topic_size}.tsv")
            gossip_hops = read_hop_mean(HERE / f"hops_gossipsub_n{topic_size}.tsv")

            writer.writerow(
                [
                    topic_size,
                    f"{our_latency[0]:.8f}",
                    f"{our_latency[1]:.8f}",
                    f"{gossip_latency[0]:.8f}",
                    f"{gossip_latency[1]:.8f}",
                    f"{our_hops:.8f}",
                    f"{gossip_hops:.8f}",
                ]
            )

    print(f"Wrote {OUTPUT.name}")


if __name__ == "__main__":
    main()
