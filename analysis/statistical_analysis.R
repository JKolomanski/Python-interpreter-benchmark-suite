suppressPackageStartupMessages({
    library(dplyr)
    library(tidyr)
    library(ggplot2)
})

# Read the results directory passed by suite.py.
folder = commandArgs(trailingOnly = TRUE)[1]
timings = read.csv(file.path(folder, "timings.csv"))

# Keep one measurement per row and preserve the original runtime order.
timings_long = timings |>
    pivot_longer(
        cols = c(process_ns, first_call_ns),
        names_to = "metric",
        values_to = "time_ns"
    ) |>
    mutate(
        runtime = factor(runtime, levels = unique(runtime)),
        metric = factor(metric, levels = unique(metric)),
        time_ms = time_ns / 1e6
    )

# Compute statistics in milliseconds for each runtime and metric.
summary_table = timings_long |>
    group_by(metric, runtime) |>
    summarise(
        n = n(),
        min_ms = min(time_ms),
        median_ms = median(time_ms),
        mean_ms = mean(time_ms),
        max_ms = max(time_ms),
        .groups = "drop"
    ) |>
    relocate(runtime)

write.csv(summary_table, file.path(folder, "summary.csv"), row.names = FALSE)

# Display every trial once, including outliers. Jitter only the horizontal position.
panels = c(process_ns = "Full process", first_call_ns = "First function call")
set.seed(1)

timing_plot = ggplot(timings_long, aes(x = runtime, y = time_ms)) +
    geom_boxplot(width = 0.5, outlier.shape = NA, fill = "#CDE9E7", colour = "#134A55") +
    geom_jitter(width = 0.12, height = 0, alpha = 0.7, colour = "#B44A24", size = 2) +
    scale_y_log10(labels = function(x) format(x, scientific = FALSE, trim = TRUE)) +
    facet_wrap(~metric, scales = "free_y", labeller = as_labeller(panels)) +
    labs(x = NULL, y = "Time (ms, log scale)", caption = "Each point represents one trial.") +
    theme_minimal(base_size = 12) +
    theme(strip.text = element_text(face = "bold"), panel.grid.major.x = element_blank())

ggsave(file.path(folder, "timings.png"), timing_plot, width = 12, height = 5, dpi = 180, bg = "white")
