# Emergency Medicine Scraper - Shiny App

This is an R Shiny version of the Emergency Medicine Scraper web interface, providing the same functionality as the Flask version but built with R Shiny.

## Features

- **Article Display**: Shows scraped emergency medicine articles from JSON data
- **Statistics Dashboard**: Displays counts of articles and Anki decks
- **Anki Deck Downloads**: Provides download links for generated Anki flashcard decks
- **Responsive Design**: Mobile-friendly interface with emergency medicine themed styling
- **Auto-refresh**: Data refreshes every 30 seconds automatically
- **Empty State Handling**: Graceful display when no data is available

## Requirements

- R (version 3.6 or higher)
- Required R packages:
  - shiny
  - shinydashboard
  - DT
  - jsonlite
  - htmltools

## Installation & Setup

1. **Install R packages**:
   ```r
   install.packages(c("shiny", "shinydashboard", "DT", "jsonlite", "htmltools"))
   ```

2. **Navigate to the shiny_app directory**:
   ```bash
   cd /home/bsaunders/code/emergency_med_scraper/shiny_app
   ```

3. **Run the application**:
   ```r
   # Option 1: Using the deployment script
   source("deploy.R")
   
   # Option 2: Direct run
   shiny::runApp(".", port = 3838)
   
   # Option 3: Using RStudio
   # Open app.R in RStudio and click "Run App"
   ```

## File Structure

```
shiny_app/
├── app.R              # Main Shiny application file
├── deploy.R           # Deployment script with package installation
├── run_app.R          # Simple run script
├── README.md          # This file
└── www/
    └── custom.css     # Custom CSS styling
```

## Data Sources

The app expects the following data structure from the parent directory:

- `../summaries/latest_articles.json` - JSON file containing article data
- `../anki_decks/` - Directory containing .apkg Anki deck files

## Deployment Options

### Local Development
```r
shiny::runApp(".", port = 3838, host = "127.0.0.1")
```

### ShinyApps.io
```r
# Install rsconnect if not already installed
install.packages("rsconnect")

# Configure your ShinyApps.io account
rsconnect::setAccountInfo(name="your-account", 
                         token="your-token", 
                         secret="your-secret")

# Deploy the app
rsconnect::deployApp(".")
```

### Shiny Server
Copy the entire `shiny_app` directory to your Shiny Server apps directory.

### Docker (Future Enhancement)
A Dockerfile can be created for containerized deployment.

## Styling

The app uses custom CSS that matches the Flask version:
- Emergency medicine red color scheme (#dc3545)
- Responsive grid layout
- Hover effects and transitions
- Professional medical interface design

## Features Comparison with Flask Version

| Feature | Flask | Shiny | Status |
|---------|-------|-------|--------|
| Article listing | ✅ | ✅ | Complete |
| Anki deck downloads | ✅ | ✅ | Complete |
| Statistics display | ✅ | ✅ | Complete |
| Custom CSS styling | ✅ | ✅ | Complete |
| Responsive design | ✅ | ✅ | Complete |
| Auto-refresh | ❌ | ✅ | Enhanced |
| Empty state handling | ✅ | ✅ | Complete |

## Troubleshooting

### Common Issues

1. **Package installation errors**:
   ```r
   # Try installing packages individually
   install.packages("shiny", dependencies = TRUE)
   ```

2. **Data not loading**:
   - Check that `../summaries/latest_articles.json` exists
   - Verify JSON format is valid
   - Ensure proper file permissions

3. **CSS not loading**:
   - Verify `www/custom.css` exists in the app directory
   - Check file permissions

4. **Port already in use**:
   ```r
   # Use a different port
   shiny::runApp(".", port = 3839)
   ```

## Development

To modify the app:

1. **UI changes**: Edit the `ui` section in `app.R`
2. **Server logic**: Edit the `server` function in `app.R`
3. **Styling**: Modify `www/custom.css`
4. **Data processing**: Update the reactive functions in the server

## License

MIT License - Same as the parent Emergency Medicine Scraper project.
