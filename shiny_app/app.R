# Emergency Medicine Scraper - Shiny App
library(shiny)
library(shinydashboard)
library(DT)
library(jsonlite)
library(htmltools)

# Define paths
base_dir <- dirname(getwd())
articles_path <- file.path(base_dir, "summaries", "latest_articles.json")
anki_decks_dir <- file.path(base_dir, "anki_decks")

# Function to load articles
load_articles <- function() {
  if (file.exists(articles_path)) {
    tryCatch({
      articles <- fromJSON(articles_path)
      return(articles)
    }, error = function(e) {
      return(data.frame())
    })
  } else {
    return(data.frame())
  }
}

# Function to get Anki deck files
get_anki_files <- function() {
  if (dir.exists(anki_decks_dir)) {
    files <- list.files(anki_decks_dir, pattern = "\\.apkg$", full.names = FALSE)
    return(sort(files, decreasing = TRUE))
  } else {
    return(character(0))
  }
}

# Define UI
ui <- fluidPage(
  # Custom CSS
  tags$head(
    tags$link(rel = "stylesheet", type = "text/css", href = "custom.css"),
    tags$meta(name = "viewport", content = "width=device-width, initial-scale=1.0")
  ),
  
  # Header
  div(class = "em-header",
    div(class = "container",
      h1("Emergency Medicine Articles", class = "header-title"),
      p("Latest articles and Anki flashcards for emergency medicine study", 
        class = "subtitle")
    )
  ),
  
  # Main content
  div(class = "container main-content",
    
    # Stats section
    fluidRow(
      div(class = "stats-container",
        div(class = "stat-card",
          div(class = "stat-number", textOutput("article_count")),
          div(class = "stat-label", "Articles")
        ),
        div(class = "stat-card",
          div(class = "stat-number", textOutput("deck_count")),
          div(class = "stat-label", "Anki Decks")
        )
      )
    ),
    
    # Articles section
    div(class = "section-container",
      h2("Recent Articles", class = "section-header"),
      div(id = "articles-section",
        conditionalPanel(
          condition = "output.has_articles",
          div(class = "article-list", uiOutput("articles_list"))
        ),
        conditionalPanel(
          condition = "!output.has_articles",
          div(class = "empty-state",
            div(class = "empty-state-icon", "📰"),
            p("No articles found. Run the scraper to fetch the latest content.")
          )
        )
      )
    ),
    
    # Anki decks section
    div(class = "anki-section",
      h2("Anki Decks", class = "section-header"),
      div(id = "anki-section",
        conditionalPanel(
          condition = "output.has_decks",
          div(class = "anki-list", uiOutput("anki_list"))
        ),
        conditionalPanel(
          condition = "!output.has_decks",
          div(class = "empty-state",
            div(class = "empty-state-icon", "🗂️"),
            p("No Anki decks available yet.")
          )
        )
      )
    )
  ),
  
  # Footer
  div(class = "footer",
    div(class = "container",
      p("Emergency Medicine Scraper © 2024")
    )
  )
)

# Define server logic
server <- function(input, output, session) {
  
  # Reactive values
  articles_data <- reactive({
    invalidateLater(30000)  # Refresh every 30 seconds
    load_articles()
  })
  
  anki_files <- reactive({
    invalidateLater(30000)  # Refresh every 30 seconds
    get_anki_files()
  })
  
  # Output article count
  output$article_count <- renderText({
    articles <- articles_data()
    if (is.data.frame(articles) && nrow(articles) > 0) {
      return(as.character(nrow(articles)))
    } else {
      return("0")
    }
  })
  
  # Output deck count
  output$deck_count <- renderText({
    files <- anki_files()
    return(as.character(length(files)))
  })
  
  # Check if articles exist
  output$has_articles <- reactive({
    articles <- articles_data()
    return(is.data.frame(articles) && nrow(articles) > 0)
  })
  outputOptions(output, "has_articles", suspendWhenHidden = FALSE)
  
  # Check if decks exist
  output$has_decks <- reactive({
    files <- anki_files()
    return(length(files) > 0)
  })
  outputOptions(output, "has_decks", suspendWhenHidden = FALSE)
  
  # Render articles list
  output$articles_list <- renderUI({
    articles <- articles_data()
    
    if (!is.data.frame(articles) || nrow(articles) == 0) {
      return(NULL)
    }
    
    article_items <- lapply(1:nrow(articles), function(i) {
      article <- articles[i, ]
      
      # Create article item
      div(class = "article-item",
        a(href = if("url" %in% names(article)) article$url else "#", 
          target = "_blank",
          if("title" %in% names(article)) article$title else "Untitled Article",
          if(i <= 3) span(class = "badge-new", "New") else NULL
        ),
        if("source" %in% names(article) && !is.na(article$source)) {
          span(class = "article-source", article$source)
        } else NULL
      )
    })
    
    return(article_items)
  })
  
  # Render Anki decks list
  output$anki_list <- renderUI({
    files <- anki_files()
    
    if (length(files) == 0) {
      return(NULL)
    }
    
    deck_items <- lapply(files, function(file) {
      div(class = "anki-item",
        span(file),
        a(href = paste0("anki_decks/", file),
          class = "anki-download",
          download = file,
          "Download"
        )
      )
    })
    
    return(deck_items)
  })
}

# Run the application
shinyApp(ui = ui, server = server)
