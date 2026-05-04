import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import re

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Библиотека фильмов")
        self.root.geometry("900x650")
        self.root.resizable(True, True)
        
        # Data storage
        self.movies = []
        self.data_file = "movies.json"
        
        # Available genres
        self.genres = ["Боевик", "Драма", "Комедия", "Ужасы", "Фантастика", 
                       "Романтика", "Триллер", "Детектив", "Приключения", 
                       "Аниме", "Документальный", "Мюзикл", "Вестерн"]
        
        # Load existing data
        self.load_data()
        
        # Setup UI
        self.setup_ui()
        
        # Refresh table
        self.refresh_table()
    
    def setup_ui(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # ==================== INPUT FRAME ====================
        input_frame = ttk.LabelFrame(main_frame, text="Добавить фильм", padding="10")
        input_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Title
        ttk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.title_var = tk.StringVar()
        self.title_entry = ttk.Entry(input_frame, textvariable=self.title_var, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Genre
        ttk.Label(input_frame, text="Жанр:").grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.genre_var = tk.StringVar()
        self.genre_combo = ttk.Combobox(input_frame, textvariable=self.genre_var, 
                                         values=self.genres, width=20)
        self.genre_combo.grid(row=0, column=3, padx=5, pady=5)
        
        # Year
        ttk.Label(input_frame, text="Год выпуска:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.year_var = tk.StringVar()
        self.year_entry = ttk.Entry(input_frame, textvariable=self.year_var, width=10)
        self.year_entry.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Rating
        ttk.Label(input_frame, text="Рейтинг (0-10):").grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)
        self.rating_var = tk.StringVar()
        self.rating_entry = ttk.Entry(input_frame, textvariable=self.rating_var, width=10)
        self.rating_entry.grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)
        
        # Add button
        self.add_button = ttk.Button(input_frame, text="Добавить фильм", command=self.add_movie)
        self.add_button.grid(row=2, column=0, columnspan=4, pady=10)
        
        # ==================== FILTER FRAME ====================
        filter_frame = ttk.LabelFrame(main_frame, text="Фильтрация", padding="10")
        filter_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Filter by genre
        ttk.Label(filter_frame, text="Фильтр по жанру:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_genre_var = tk.StringVar(value="Все")
        filter_genres = ["Все"] + self.genres
        self.filter_genre_combo = ttk.Combobox(filter_frame, textvariable=self.filter_genre_var, 
                                                values=filter_genres, width=20)
        self.filter_genre_combo.grid(row=0, column=1, padx=5, pady=5)
        self.filter_genre_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_table())
        
        # Filter by year
        ttk.Label(filter_frame, text="Фильтр по году:").grid(row=0, column=2, padx=5, pady=5)
        self.filter_year_var = tk.StringVar()
        self.filter_year_entry = ttk.Entry(filter_frame, textvariable=self.filter_year_var, width=10)
        self.filter_year_entry.grid(row=0, column=3, padx=5, pady=5)
        
        # Filter buttons
        self.apply_filter_button = ttk.Button(filter_frame, text="Применить фильтр", 
                                               command=self.refresh_table)
        self.apply_filter_button.grid(row=0, column=4, padx=5, pady=5)
        
        self.clear_filter_button = ttk.Button(filter_frame, text="Очистить фильтры", 
                                               command=self.clear_filters)
        self.clear_filter_button.grid(row=0, column=5, padx=5, pady=5)
        
        # ==================== TABLE FRAME ====================
        table_frame = ttk.LabelFrame(main_frame, text="Список фильмов", padding="10")
        table_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Create Treeview
        columns = ("Название", "Жанр", "Год", "Рейтинг")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Define headings
        self.tree.heading("Название", text="Название")
        self.tree.heading("Жанр", text="Жанр")
        self.tree.heading("Год", text="Год")
        self.tree.heading("Рейтинг", text="Рейтинг")
        
        # Define columns
        self.tree.column("Название", width=300)
        self.tree.column("Жанр", width=150)
        self.tree.column("Год", width=100)
        self.tree.column("Рейтинг", width=100)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Grid layout for table
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # ==================== BUTTONS FRAME ====================
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=3, column=0, columnspan=3, pady=10)
        
        # Delete button
        self.delete_button = ttk.Button(buttons_frame, text="Удалить выбранный фильм", 
                                         command=self.delete_movie)
        self.delete_button.grid(row=0, column=0, padx=5)
        
        # Edit button
        self.edit_button = ttk.Button(buttons_frame, text="Редактировать фильм", 
                                       command=self.edit_movie)
        self.edit_button.grid(row=0, column=1, padx=5)
        
        # Save button
        self.save_button = ttk.Button(buttons_frame, text="Сохранить в JSON", 
                                       command=self.save_data)
        self.save_button.grid(row=0, column=2, padx=5)
        
        # Load button
        self.load_button = ttk.Button(buttons_frame, text="Загрузить из JSON", 
                                       command=self.load_data)
        self.load_button.grid(row=0, column=3, padx=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
    
    def validate_year(self, year_string):
        """Validate year (number between 1888 and current year)"""
        try:
            year = int(year_string)
            return 1888 <= year <= 2026
        except ValueError:
            return False
    
    def validate_rating(self, rating_string):
        """Validate rating (number between 0 and 10)"""
        try:
            rating = float(rating_string)
            return 0 <= rating <= 10
        except ValueError:
            return False
    
    def add_movie(self):
        """Add a new movie"""
        title = self.title_var.get().strip()
        genre = self.genre_var.get()
        year = self.year_var.get().strip()
        rating = self.rating_var.get().strip()
        
        # Validate inputs
        if not title:
            messagebox.showerror("Ошибка", "Пожалуйста, введите название фильма")
            return
        
        if not genre:
            messagebox.showerror("Ошибка", "Пожалуйста, выберите жанр")
            return
        
        if not year:
            messagebox.showerror("Ошибка", "Пожалуйста, введите год выпуска")
            return
        
        if not self.validate_year(year):
            messagebox.showerror("Ошибка", "Неверный год. Год должен быть числом от 1888 до 2026")
            return
        
        if not rating:
            messagebox.showerror("Ошибка", "Пожалуйста, введите рейтинг")
            return
        
        if not self.validate_rating(rating):
            messagebox.showerror("Ошибка", "Рейтинг должен быть числом от 0 до 10")
            return
        
        # Check for duplicate
        for movie in self.movies:
            if movie['title'].lower() == title.lower() and movie['year'] == int(year):
                messagebox.showerror("Ошибка", "Фильм с таким названием и годом уже существует")
                return
        
        # Add movie
        movie = {
            "title": title,
            "genre": genre,
            "year": int(year),
            "rating": float(rating)
        }
        
        self.movies.append(movie)
        self.save_data()
        self.refresh_table()
        
        # Clear inputs
        self.title_var.set("")
        self.genre_var.set("")
        self.year_var.set("")
        self.rating_var.set("")
        
        messagebox.showinfo("Успех", f"Фильм '{title}' успешно добавлен!")
    
    def delete_movie(self):
        """Delete selected movie"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите фильм для удаления")
            return
        
        # Get the selected item
        item = selected_item[0]
        values = self.tree.item(item, 'values')
        
        # Find and remove the movie
        for i, movie in enumerate(self.movies):
            if (movie['title'] == values[0] and 
                movie['genre'] == values[1] and 
                str(movie['year']) == values[2] and 
                str(movie['rating']) == values[3]):
                del self.movies[i]
                break
        
        self.save_data()
        self.refresh_table()
        messagebox.showinfo("Успех", "Фильм удален!")
    
    def edit_movie(self):
        """Edit selected movie"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите фильм для редактирования")
            return
        
        # Get the selected item
        item = selected_item[0]
        values = self.tree.item(item, 'values')
        
        # Find the movie
        for movie in self.movies:
            if (movie['title'] == values[0] and 
                movie['genre'] == values[1] and 
                str(movie['year']) == values[2] and 
                str(movie['rating']) == values[3]):
                
                # Fill input fields with movie data
                self.title_var.set(movie['title'])
                self.genre_var.set(movie['genre'])
                self.year_var.set(str(movie['year']))
                self.rating_var.set(str(movie['rating']))
                
                # Remove old movie
                self.movies.remove(movie)
                self.save_data()
                self.refresh_table()
                
                messagebox.showinfo("Информация", "Теперь вы можете отредактировать данные и нажать 'Добавить фильм'")
                break
    
    def refresh_table(self):
        """Refresh the table with current filters"""
        # Clear current items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Apply filters
        filter_genre = self.filter_genre_var.get()
        filter_year = self.filter_year_var.get().strip()
        
        filtered_movies = self.movies.copy()
        
        # Filter by genre
        if filter_genre != "Все":
            filtered_movies = [m for m in filtered_movies if m['genre'] == filter_genre]
        
        # Filter by year
        if filter_year:
            try:
                year = int(filter_year)
                filtered_movies = [m for m in filtered_movies if m['year'] == year]
            except ValueError:
                messagebox.showerror("Ошибка", "Год фильтра должен быть числом")
                return
        
        # Sort by title
        filtered_movies.sort(key=lambda x: x['title'])
        
        # Add to table with color coding for rating
        for movie in filtered_movies:
            rating = movie['rating']
            rating_text = f"{rating:.1f}"
            
            # Add to tree
            self.tree.insert("", tk.END, values=(
                movie['title'],
                movie['genre'],
                movie['year'],
                rating_text
            ))
    
    def clear_filters(self):
        """Clear all filters"""
        self.filter_genre_var.set("Все")
        self.filter_year_var.set("")
        self.refresh_table()
        messagebox.showinfo("Успех", "Фильтры очищены")
    
    def save_data(self):
        """Save data to JSON file"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.movies, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {str(e)}")
            return False
    
    def load_data(self):
        """Load data from JSON file"""
        if not os.path.exists(self.data_file):
            self.movies = []
            return
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.movies = json.load(f)
            self.refresh_table()
            messagebox.showinfo("Успех", f"Загружено {len(self.movies)} фильмов")
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {str(e)}")
            self.movies = []
            return False

def main():
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()

if __name__ == "__main__":
    main()