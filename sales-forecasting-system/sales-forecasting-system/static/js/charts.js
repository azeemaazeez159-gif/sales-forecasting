async function loadForecastChart(datasetId) {
    const statusElement = document.getElementById("chart-status");
    const barStatusElement = document.getElementById("bar-chart-status");
    const canvas = document.getElementById("forecastChart");
    const barCanvas = document.getElementById("forecastBarChart");

    if (!datasetId || (!canvas && !barCanvas)) {
        return;
    }

    try {
        const response = await fetch(`/forecast/${datasetId}/chart-data`);
        if (!response.ok) {
            throw new Error("Unable to load chart data");
        }

        const chartData = await response.json();
        const labels = [
            ...new Set([
                ...chartData.actual.map((item) => item.date),
                ...chartData.predicted.map((item) => item.date),
            ]),
        ].sort();

        const actualByDate = new Map(
            chartData.actual.map((item) => [item.date, item.sales])
        );
        const predictedByDate = new Map(
            chartData.predicted.map((item) => [item.date, item.sales])
        );

        const actualSeries = labels.map((date) =>
            actualByDate.has(date) ? actualByDate.get(date) : null
        );
        const predictedSeries = labels.map((date) =>
            predictedByDate.has(date) ? predictedByDate.get(date) : null
        );

        if (canvas) {
            new Chart(canvas, {
                type: "line",
                data: {
                    labels,
                    datasets: [
                        {
                            label: "Actual Sales",
                            data: actualSeries,
                            borderColor: "#2563eb",
                            backgroundColor: "rgba(37, 99, 235, 0.1)",
                            tension: 0.25,
                            spanGaps: false,
                        },
                        {
                            label: "Predicted Sales",
                            data: predictedSeries,
                            borderColor: "#dc2626",
                            backgroundColor: "rgba(220, 38, 38, 0.1)",
                            borderDash: [6, 4],
                            tension: 0.25,
                            spanGaps: false,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    interaction: {
                        mode: "index",
                        intersect: false,
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: "Date",
                            },
                        },
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: "Sales",
                            },
                        },
                    },
                },
            });
        }

        if (barCanvas && chartData.predicted.length > 0) {
            const predictedLabels = chartData.predicted.map((item) => item.date);
            const predictedValues = chartData.predicted.map((item) => item.sales);
            const maxValue = Math.max(...predictedValues);
            const minValue = Math.min(...predictedValues);
            const barColors = predictedValues.map((value) => {
                if (value === maxValue) {
                    return "rgba(22, 163, 74, 0.82)";
                }

                if (value === minValue) {
                    return "rgba(220, 38, 38, 0.78)";
                }

                return "rgba(37, 99, 235, 0.72)";
            });

            new Chart(barCanvas, {
                type: "bar",
                data: {
                    labels: predictedLabels,
                    datasets: [
                        {
                            label: "Predicted Sales",
                            data: predictedValues,
                            backgroundColor: barColors,
                            borderColor: barColors.map((color) => color.replace("0.", "1.")),
                            borderWidth: 1,
                            borderRadius: 5,
                            maxBarThickness: 34,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        tooltip: {
                            callbacks: {
                                afterLabel(context) {
                                    const value = context.parsed.y;
                                    if (value === maxValue) {
                                        return "Highest forecast day";
                                    }

                                    if (value === minValue) {
                                        return "Lowest forecast day";
                                    }

                                    return "";
                                },
                            },
                        },
                    },
                    scales: {
                        x: {
                            ticks: {
                                maxRotation: 45,
                                minRotation: 0,
                            },
                            title: {
                                display: true,
                                text: "Forecast Date",
                            },
                        },
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: "Predicted Sales",
                            },
                        },
                    },
                },
            });
        }

        if (statusElement) {
            statusElement.textContent = "";
        }

        if (barStatusElement) {
            barStatusElement.textContent = "";
        }
    } catch (error) {
        if (statusElement) {
            statusElement.textContent = error.message;
        }

        if (barStatusElement) {
            barStatusElement.textContent = error.message;
        }
    }
}
