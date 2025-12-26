# Run Emergency Medicine Scraper Shiny App
# This script installs required packages and runs the Shiny app

# Function to install packages if not already installed
install_if_missing <- function(packages) {
  for (pkg in packages) {
    if (!require(pkg, character.only = TRUE)) {
      install.packages(pkg, dependencies = TRUE)
      library(pkg, character.only = TRUE)
    }
  }
}

# Required packages
required_packages <- c("shiny", "shinydashboard", "DT", "jsonlite", "htmltools")

# Install missing packages
cat("Checking and installing required packages...\n")
install_if_missing(required_packages)

# Set working directory to the app directory
setwd(dirname(rstudioapi::getActiveDocumentContext()$path))

# Run the app
cat("Starting Emergency Medicine Scraper Shiny App...\n")
cat("The app will be available at: http://127.0.0.1:3838\n")
cat("Press Ctrl+C to stop the app.\n\n")

# Run the Shiny app
shiny::runApp(".", port = 3838, host = "127.0.0.1", launch.browser = TRUE)
