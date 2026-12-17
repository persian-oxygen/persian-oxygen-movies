package main

import (
	"context"
	"encoding/json"
	"log"
	"net/http"
	"strconv"
	"strings"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
)

type GenreResponse struct {
	ID      int64  `json:"id"`
	TitleFA string `json:"title_fa"`
	TitleEN string `json:"title_en"`
	Slug    string `json:"slug"`
}

type MovieResponse struct {
	ID              int64           `json:"id"`
	TitleFA         string          `json:"title_fa"`
	TitleEN         string          `json:"title_en"`
	Slug            string          `json:"slug"`
	ReleaseYear     int             `json:"release_year"`
	ContentType     string          `json:"content_type"`
	AgeRating       string          `json:"age_rating"`
	Duration        int             `json:"duration"`
	Country         string          `json:"country"`
	Language        string          `json:"language"`
	Rating          float64         `json:"rating"`
	RatingCount     int             `json:"rating_count"`
	PopularityScore float64         `json:"popularity_score"`
	IsFeatured      bool            `json:"is_featured"`
	Poster          string          `json:"poster"`
	Backdrop        string          `json:"backdrop"`
	Genres          []GenreResponse `json:"genres"`
}

// loadMovieGenres loads genres for multiple movies in one query.
func loadMovieGenres(
	ctx context.Context,
	dbPool *pgxpool.Pool,
	movies []MovieResponse,
) error {
	if len(movies) == 0 {
		return nil
	}

	movieIDs := make([]int64, 0, len(movies))
	movieIndexes := make(map[int64]int, len(movies))

	for i := range movies {
		movies[i].Genres = make([]GenreResponse, 0)
		movieIDs = append(movieIDs, movies[i].ID)
		movieIndexes[movies[i].ID] = i
	}

	query := `
		SELECT
			mg.movie_id,
			g.id,
			COALESCE(g.title_fa, ''),
			COALESCE(g.title_en, ''),
			COALESCE(g.slug, '')
		FROM blog_movie_genres mg
		JOIN blog_genre g ON g.id = mg.genre_id
		WHERE mg.movie_id = ANY($1::bigint[])
		  AND g.status = TRUE
		ORDER BY g.title_en
	`

	rows, err := dbPool.Query(ctx, query, movieIDs)
	if err != nil {
		return err
	}
	defer rows.Close()

	for rows.Next() {
		var movieID int64
		var genre GenreResponse

		if err := rows.Scan(
			&movieID,
			&genre.ID,
			&genre.TitleFA,
			&genre.TitleEN,
			&genre.Slug,
		); err != nil {
			return err
		}

		if index, ok := movieIndexes[movieID]; ok {
			movies[index].Genres = append(movies[index].Genres, genre)
		}
	}

	return rows.Err()
}

func moviesHandler(dbPool *pgxpool.Pool) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		queryParams := r.URL.Query()

		page := 1
		limit := 20

		if value := queryParams.Get("page"); value != "" {
			parsed, err := strconv.Atoi(value)
			if err != nil || parsed < 1 {
				http.Error(w, "page must be a positive integer", http.StatusBadRequest)
				return
			}
			page = parsed
		}

		if value := queryParams.Get("limit"); value != "" {
			parsed, err := strconv.Atoi(value)
			if err != nil || parsed < 1 || parsed > 100 {
				http.Error(w, "limit must be between 1 and 100", http.StatusBadRequest)
				return
			}
			limit = parsed
		}

		contentType := queryParams.Get("content_type")
		genre := strings.TrimSpace(queryParams.Get("genre"))
		year := queryParams.Get("year")

		yearValue := 0
		if year != "" {
			parsedYear, err := strconv.Atoi(year)
			if err != nil || parsedYear < 1888 || parsedYear > 2200 {
				http.Error(w, "Invalid release year", http.StatusBadRequest)
				return
			}
			yearValue = parsedYear
		}

		sortBy := queryParams.Get("sort")
		orderBy := "release_year DESC, created DESC"

		switch sortBy {
		case "", "newest":
			orderBy = "release_year DESC, created DESC"
		case "oldest":
			orderBy = "release_year ASC, created ASC"
		case "rating":
			orderBy = "rating DESC, rating_count DESC"
		case "popularity":
			orderBy = "popularity_score DESC, release_year DESC"
		default:
			http.Error(w, "Invalid sort value", http.StatusBadRequest)
			return
		}

		offset := (page - 1) * limit

		ctx, cancel := context.WithTimeout(r.Context(), 5*time.Second)
		defer cancel()

		var total int

		countQuery := `
			SELECT COUNT(*)
			FROM blog_movie
			WHERE is_published = TRUE
			  AND ($1 = '' OR content_type = $1)
			  AND ($2 = 0 OR release_year = $2)
			  AND (
				$3 = ''
				OR EXISTS (
					SELECT 1
					FROM blog_movie_genres mg
					JOIN blog_genre g ON g.id = mg.genre_id
					WHERE mg.movie_id = blog_movie.id
					  AND g.slug = $3
					  AND g.status = TRUE
				)
			  )
		`

		err := dbPool.QueryRow(
			ctx,
			countQuery,
			contentType,
			yearValue,
			genre,
		).Scan(&total)

		if err != nil {
			log.Printf("Failed to count movies: %v", err)
			http.Error(w, "Failed to count movies", http.StatusInternalServerError)
			return
		}

		movieQuery := `
			SELECT
				id,
				COALESCE(title_fa, ''),
				COALESCE(title_en, ''),
				slug,
				release_year,
				content_type,
				COALESCE(age_rating, ''),
				COALESCE(duration, 0),
				COALESCE(country, ''),
				COALESCE(language, ''),
				rating,
				rating_count,
				popularity_score,
				is_featured,
				COALESCE(poster, ''),
				COALESCE(backdrop, '')
			FROM blog_movie
			WHERE is_published = TRUE
			  AND ($1 = '' OR content_type = $1)
			  AND ($2 = 0 OR release_year = $2)
			  AND (
				$3 = ''
				OR EXISTS (
					SELECT 1
					FROM blog_movie_genres mg
					JOIN blog_genre g ON g.id = mg.genre_id
					WHERE mg.movie_id = blog_movie.id
					  AND g.slug = $3
					  AND g.status = TRUE
				)
			  )
			ORDER BY ` + orderBy + `
			LIMIT $4 OFFSET $5
		`

		rows, err := dbPool.Query(
			ctx,
			movieQuery,
			contentType,
			yearValue,
			genre,
			limit,
			offset,
		)

		if err != nil {
			log.Printf("Failed to fetch movies: %v", err)
			http.Error(w, "Failed to fetch movies", http.StatusInternalServerError)
			return
		}

		movies := make([]MovieResponse, 0)

		for rows.Next() {
			var movie MovieResponse

			err := rows.Scan(
				&movie.ID,
				&movie.TitleFA,
				&movie.TitleEN,
				&movie.Slug,
				&movie.ReleaseYear,
				&movie.ContentType,
				&movie.AgeRating,
				&movie.Duration,
				&movie.Country,
				&movie.Language,
				&movie.Rating,
				&movie.RatingCount,
				&movie.PopularityScore,
				&movie.IsFeatured,
				&movie.Poster,
				&movie.Backdrop,
			)

			if err != nil {
				rows.Close()
				log.Printf("Failed to scan movie: %v", err)
				http.Error(w, "Failed to read movies", http.StatusInternalServerError)
				return
			}

			movies = append(movies, movie)
		}

		if err := rows.Err(); err != nil {
			rows.Close()
			log.Printf("Failed while reading movies: %v", err)
			http.Error(w, "Failed to read movies", http.StatusInternalServerError)
			return
		}
		rows.Close()

		if err := loadMovieGenres(ctx, dbPool, movies); err != nil {
			log.Printf("Failed to load movie genres: %v", err)
			http.Error(w, "Failed to load movie genres", http.StatusInternalServerError)
			return
		}

		totalPages := 0
		if total > 0 {
			totalPages = (total + limit - 1) / limit
		}

		response := map[string]interface{}{
			"data": movies,
			"pagination": map[string]interface{}{
				"page":        page,
				"limit":       limit,
				"total":       total,
				"total_pages": totalPages,
			},
		}

		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.WriteHeader(http.StatusOK)

		if err := json.NewEncoder(w).Encode(response); err != nil {
			log.Printf("Failed to encode movies response: %v", err)
		}
	}
}

func movieDetailHandler(dbPool *pgxpool.Pool) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		slug := r.PathValue("slug")

		ctx, cancel := context.WithTimeout(r.Context(), 5*time.Second)
		defer cancel()

		query := `
			SELECT
				id,
				COALESCE(title_fa, ''),
				COALESCE(title_en, ''),
				slug,
				release_year,
				content_type,
				COALESCE(age_rating, ''),
				COALESCE(duration, 0),
				COALESCE(country, ''),
				COALESCE(language, ''),
				rating,
				rating_count,
				popularity_score,
				is_featured,
				COALESCE(poster, ''),
				COALESCE(backdrop, '')
			FROM blog_movie
			WHERE slug = $1
			  AND is_published = TRUE
		`

		var movie MovieResponse

		err := dbPool.QueryRow(ctx, query, slug).Scan(
			&movie.ID,
			&movie.TitleFA,
			&movie.TitleEN,
			&movie.Slug,
			&movie.ReleaseYear,
			&movie.ContentType,
			&movie.AgeRating,
			&movie.Duration,
			&movie.Country,
			&movie.Language,
			&movie.Rating,
			&movie.RatingCount,
			&movie.PopularityScore,
			&movie.IsFeatured,
			&movie.Poster,
			&movie.Backdrop,
		)

		if err != nil {
			if err == pgx.ErrNoRows {
				http.Error(w, "Movie not found", http.StatusNotFound)
				return
			}

			log.Printf("Failed to fetch movie details: %v", err)
			http.Error(w, "Failed to fetch movie", http.StatusInternalServerError)
			return
		}

		movies := []MovieResponse{movie}

		if err := loadMovieGenres(ctx, dbPool, movies); err != nil {
			log.Printf("Failed to load movie genres: %v", err)
			http.Error(w, "Failed to load movie genres", http.StatusInternalServerError)
			return
		}

		movie = movies[0]

		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.WriteHeader(http.StatusOK)

		if err := json.NewEncoder(w).Encode(movie); err != nil {
			log.Printf("Failed to encode movie details: %v", err)
		}
	}
}

func searchMoviesHandler(dbPool *pgxpool.Pool) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		queryParams := r.URL.Query()

		searchTerm := strings.TrimSpace(queryParams.Get("q"))
		if searchTerm == "" {
			http.Error(w, "Search query is required", http.StatusBadRequest)
			return
		}

		genre := strings.TrimSpace(queryParams.Get("genre"))

		page := 1
		limit := 30

		if value := queryParams.Get("page"); value != "" {
			parsed, err := strconv.Atoi(value)
			if err != nil || parsed < 1 {
				http.Error(w, "page must be a positive integer", http.StatusBadRequest)
				return
			}
			page = parsed
		}

		if value := queryParams.Get("limit"); value != "" {
			parsed, err := strconv.Atoi(value)
			if err != nil || parsed < 1 || parsed > 100 {
				http.Error(w, "limit must be between 1 and 100", http.StatusBadRequest)
				return
			}
			limit = parsed
		}

		offset := (page - 1) * limit
		searchPattern := "%" + searchTerm + "%"

		ctx, cancel := context.WithTimeout(r.Context(), 5*time.Second)
		defer cancel()

		var total int

		countQuery := `
			SELECT COUNT(*)
			FROM blog_movie
			WHERE is_published = TRUE
			  AND (
				title_fa ILIKE $1
				OR title_en ILIKE $1
			  )
			  AND (
				$2 = ''
				OR EXISTS (
					SELECT 1
					FROM blog_movie_genres mg
					JOIN blog_genre g ON g.id = mg.genre_id
					WHERE mg.movie_id = blog_movie.id
					  AND g.slug = $2
					  AND g.status = TRUE
				)
			  )
		`

		err := dbPool.QueryRow(
			ctx,
			countQuery,
			searchPattern,
			genre,
		).Scan(&total)

		if err != nil {
			log.Printf("Failed to count search results: %v", err)
			http.Error(w, "Failed to count search results", http.StatusInternalServerError)
			return
		}

		query := `
			SELECT
				id,
				COALESCE(title_fa, ''),
				COALESCE(title_en, ''),
				slug,
				release_year,
				content_type,
				COALESCE(age_rating, ''),
				COALESCE(duration, 0),
				COALESCE(country, ''),
				COALESCE(language, ''),
				rating,
				rating_count,
				popularity_score,
				is_featured,
				COALESCE(poster, ''),
				COALESCE(backdrop, '')
			FROM blog_movie
			WHERE is_published = TRUE
			  AND (
				title_fa ILIKE $1
				OR title_en ILIKE $1
			  )
			  AND (
				$2 = ''
				OR EXISTS (
					SELECT 1
					FROM blog_movie_genres mg
					JOIN blog_genre g ON g.id = mg.genre_id
					WHERE mg.movie_id = blog_movie.id
					  AND g.slug = $2
					  AND g.status = TRUE
				)
			  )
			ORDER BY popularity_score DESC, release_year DESC
			LIMIT $3 OFFSET $4
		`

		rows, err := dbPool.Query(
			ctx,
			query,
			searchPattern,
			genre,
			limit,
			offset,
		)

		if err != nil {
			log.Printf("Movie search failed: %v", err)
			http.Error(w, "Search failed", http.StatusInternalServerError)
			return
		}

		movies := make([]MovieResponse, 0)

		for rows.Next() {
			var movie MovieResponse

			err := rows.Scan(
				&movie.ID,
				&movie.TitleFA,
				&movie.TitleEN,
				&movie.Slug,
				&movie.ReleaseYear,
				&movie.ContentType,
				&movie.AgeRating,
				&movie.Duration,
				&movie.Country,
				&movie.Language,
				&movie.Rating,
				&movie.RatingCount,
				&movie.PopularityScore,
				&movie.IsFeatured,
				&movie.Poster,
				&movie.Backdrop,
			)

			if err != nil {
				rows.Close()
				log.Printf("Failed to scan search result: %v", err)
				http.Error(w, "Failed to read search results", http.StatusInternalServerError)
				return
			}

			movies = append(movies, movie)
		}

		if err := rows.Err(); err != nil {
			rows.Close()
			log.Printf("Failed while reading search results: %v", err)
			http.Error(w, "Failed to read search results", http.StatusInternalServerError)
			return
		}
		rows.Close()

		if err := loadMovieGenres(ctx, dbPool, movies); err != nil {
			log.Printf("Failed to load movie genres: %v", err)
			http.Error(w, "Failed to load movie genres", http.StatusInternalServerError)
			return
		}

		totalPages := 0
		if total > 0 {
			totalPages = (total + limit - 1) / limit
		}

		response := map[string]interface{}{
			"data": movies,
			"pagination": map[string]interface{}{
				"page":        page,
				"limit":       limit,
				"total":       total,
				"total_pages": totalPages,
			},
		}

		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.WriteHeader(http.StatusOK)

		if err := json.NewEncoder(w).Encode(response); err != nil {
			log.Printf("Failed to encode search response: %v", err)
		}
	}
}
