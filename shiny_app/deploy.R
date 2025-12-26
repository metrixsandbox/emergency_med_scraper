# Deployment script for Emergency Medicine Scraper Shiny App
# This script can be used to deploy to various Shiny hosting services

# Function to check if running in RStudio
is_rstudio <- function() {
  Sys.getenv("RSTUDIO") == "1"
}

# Function to install packages if not already installed
install_if_missing <- function(packages) {
  for (pkg in packages) {
    if (!require(pkg, character.only = TRUE, quietly = TRUE)) {
      cat(paste("Installing package:", pkg, "\n"))
      install.packages(pkg, dependencies = TRUE, quiet = TRUE)
      library(pkg, character.only = TRUE, quietly = TRUE)
    }
  }
}

# Required packages
required_packages <- c("shiny", "shinydashboard", "DT", "jsonlite", "htmltools")

cat("=== Emergency Medicine Scraper - Shiny App Deployment ===\n\n")

# Install required packages
cat("1. Installing required packages...\n")
install_if_missing(required_packages)
cat("   ✓ All packages installed successfully\n\n")

# Check app structure
cat("2. Checking app structure...\n")
if (file.exists("app.R")) {
  cat("   ✓ app.R found\n")
} else {
  stop("   ✗ app.R not found in current directory")
}

if (dir.exists("www") && file.exists("www/custom.css")) {
  cat("   ✓ CSS file found\n")
} else {
  cat("   ⚠ CSS file not found, app will use default styling\n")
}

# Check data directories
base_dir <- dirname(getwd())
articles_path <- file.path(base_dir, "summaries", "latest_articles.json")
anki_decks_dir <- file.path(base_dir, "anki_decks")

if (dir.exists(dirname(articles_path))) {
  cat("   ✓ Summaries directory found\n")
} else {
  cat("   ⚠ Summaries directory not found, app will show empty state\n")
}

if (dir.exists(anki_decks_dir)) {
  cat("   ✓ Anki decks directory found\n")
} else {
  cat("   ⚠ Anki decks directory not found, app will show empty state\n")
}

cat("\n3. Deployment options:\n")
cat("   a) Local development: Run 'shiny::runApp()' in this directory\n")
cat("   b) ShinyApps.io: Use 'rsconnect::deployApp()' after setting up account\n")
cat("   c) Shiny Server: Copy this directory to your server\n")
cat("   d) Docker: Use the provided Dockerfile (if available)\n\n")

# Option to run locally
cat("4. Starting local development server...\n")
cat("   App will be available at: http://127.0.0.1:3838\n")
cat("   Press Ctrl+C or Escape to stop\n\n")

# Run the app
tryCatch({
  shiny::runApp(".", port = 3838, host = "127.0.0.1", launch.browser = TRUE)
}, interrupt = function(e) {
  cat("\n   App stopped by user\n")
}, error = function(e) {
  cat(paste("\n   Error running app:", e$message, "\n"))
})
