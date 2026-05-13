-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: May 03, 2026 at 10:44 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `sales_forecasting`
--

-- --------------------------------------------------------

--
-- Table structure for table `datasets`
--

CREATE TABLE `datasets` (
  `id` int(11) NOT NULL,
  `filename` varchar(255) DEFAULT NULL,
  `upload_date` timestamp NOT NULL DEFAULT current_timestamp(),
  `original_filename` varchar(255) DEFAULT NULL,
  `row_count` int(11) NOT NULL DEFAULT 0,
  `uploaded_at` timestamp NULL DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `datasets`
--

INSERT INTO `datasets` (`id`, `filename`, `upload_date`, `original_filename`, `row_count`, `uploaded_at`) VALUES
(4, 'sample_sales.csv', '2026-04-30 16:03:12', 'sample_sales.csv', 10, '2026-04-30 16:03:12'),
(7, '20260503124516_sample_sales.csv', '2026-05-03 07:15:16', 'sample_sales.csv', 10, NULL);

-- --------------------------------------------------------

--
-- Table structure for table `model_metrics`
--

CREATE TABLE `model_metrics` (
  `id` int(11) NOT NULL,
  `dataset_id` int(11) NOT NULL,
  `model_name` varchar(100) NOT NULL,
  `mae` decimal(12,2) DEFAULT NULL,
  `rmse` decimal(12,2) DEFAULT NULL,
  `mape` decimal(12,2) DEFAULT NULL,
  `notes` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `model_metrics`
--

INSERT INTO `model_metrics` (`id`, `dataset_id`, `model_name`, `mae`, `rmse`, `mape`, `notes`, `created_at`) VALUES
(10, 4, 'Linear Trend Forecast', 6.54, 7.89, 3.17, 'Auto-selected the best model using the last 2 historical rows as a test set. Compared models: Linear Trend Forecast: MAPE 3.17%, Moving Average Forecast: MAPE 28.39%, Weighted Moving Average Forecast: MAPE 22.66%, Weekly Seasonal Naive Forecast: MAPE 37.4', '2026-05-03 07:48:37');

-- --------------------------------------------------------

--
-- Table structure for table `predictions`
--

CREATE TABLE `predictions` (
  `id` int(11) NOT NULL,
  `dataset_id` int(11) DEFAULT NULL,
  `model_used` varchar(50) DEFAULT NULL,
  `forecast_days` int(11) DEFAULT NULL,
  `predicted_value` float DEFAULT NULL,
  `accuracy` float DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `prediction_date` date DEFAULT NULL,
  `predicted_sales` decimal(12,2) DEFAULT NULL,
  `model_name` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `predictions`
--

INSERT INTO `predictions` (`id`, `dataset_id`, `model_used`, `forecast_days`, `predicted_value`, `accuracy`, `created_at`, `prediction_date`, `predicted_sales`, `model_name`) VALUES
(299, 4, NULL, NULL, NULL, NULL, '2026-05-03 07:48:37', '2024-01-11', 215.33, 'Linear Trend Forecast'),
(300, 4, NULL, NULL, NULL, NULL, '2026-05-03 07:48:37', '2024-01-12', 227.21, 'Linear Trend Forecast'),
(301, 4, NULL, NULL, NULL, NULL, '2026-05-03 07:48:37', '2024-01-13', 239.09, 'Linear Trend Forecast'),
(302, 4, NULL, NULL, NULL, NULL, '2026-05-03 07:48:37', '2024-01-14', 250.97, 'Linear Trend Forecast'),
(303, 4, NULL, NULL, NULL, NULL, '2026-05-03 07:48:37', '2024-01-15', 262.85, 'Linear Trend Forecast'),
(304, 4, NULL, NULL, NULL, NULL, '2026-05-03 07:48:37', '2024-01-16', 274.73, 'Linear Trend Forecast'),
(305, 4, NULL, NULL, NULL, NULL, '2026-05-03 07:48:37', '2024-01-17', 286.61, 'Linear Trend Forecast');

-- --------------------------------------------------------

--
-- Table structure for table `sales_data`
--

CREATE TABLE `sales_data` (
  `id` int(11) NOT NULL,
  `dataset_id` int(11) DEFAULT NULL,
  `date` date DEFAULT NULL,
  `sales` float DEFAULT NULL,
  `sale_date` date DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `sales_data`
--

INSERT INTO `sales_data` (`id`, `dataset_id`, `date`, `sales`, `sale_date`) VALUES
(21, 4, NULL, 100, '2024-01-01'),
(22, 4, NULL, 120, '2024-01-02'),
(23, 4, NULL, 130, '2024-01-03'),
(24, 4, NULL, 90, '2024-01-04'),
(25, 4, NULL, 150, '2024-01-05'),
(26, 4, NULL, 170, '2024-01-06'),
(27, 4, NULL, 160, '2024-01-07'),
(28, 4, NULL, 180, '2024-01-08'),
(29, 4, NULL, 190, '2024-01-09'),
(30, 4, NULL, 210, '2024-01-10'),
(51, 7, NULL, 100, '2024-01-01'),
(52, 7, NULL, 120, '2024-01-02'),
(53, 7, NULL, 130, '2024-01-03'),
(54, 7, NULL, 90, '2024-01-04'),
(55, 7, NULL, 150, '2024-01-05'),
(56, 7, NULL, 170, '2024-01-06'),
(57, 7, NULL, 160, '2024-01-07'),
(58, 7, NULL, 180, '2024-01-08'),
(59, 7, NULL, 190, '2024-01-09'),
(60, 7, NULL, 210, '2024-01-10');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(100) NOT NULL,
  `email` varchar(150) DEFAULT NULL,
  `password` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `datasets`
--
ALTER TABLE `datasets`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `model_metrics`
--
ALTER TABLE `model_metrics`
  ADD PRIMARY KEY (`id`),
  ADD KEY `idx_metrics_dataset` (`dataset_id`);

--
-- Indexes for table `predictions`
--
ALTER TABLE `predictions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `dataset_id` (`dataset_id`);

--
-- Indexes for table `sales_data`
--
ALTER TABLE `sales_data`
  ADD PRIMARY KEY (`id`),
  ADD KEY `dataset_id` (`dataset_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `datasets`
--
ALTER TABLE `datasets`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=10;

--
-- AUTO_INCREMENT for table `model_metrics`
--
ALTER TABLE `model_metrics`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT for table `predictions`
--
ALTER TABLE `predictions`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=306;

--
-- AUTO_INCREMENT for table `sales_data`
--
ALTER TABLE `sales_data`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=63;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `model_metrics`
--
ALTER TABLE `model_metrics`
  ADD CONSTRAINT `model_metrics_ibfk_1` FOREIGN KEY (`dataset_id`) REFERENCES `datasets` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `predictions`
--
ALTER TABLE `predictions`
  ADD CONSTRAINT `predictions_ibfk_1` FOREIGN KEY (`dataset_id`) REFERENCES `datasets` (`id`);

--
-- Constraints for table `sales_data`
--
ALTER TABLE `sales_data`
  ADD CONSTRAINT `sales_data_ibfk_1` FOREIGN KEY (`dataset_id`) REFERENCES `datasets` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
