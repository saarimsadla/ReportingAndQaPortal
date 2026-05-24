FROM php:8.1-apache

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libcurl4-openssl-dev \
    pkg-config \
    libssl-dev \
    python3 \
    python3-pip \
    python3-venv \
    libmariadb-dev \
    golang \
    && rm -rf /var/lib/apt/lists/*

# Symlink python to python3 since the PHP scripts call "python"
RUN ln -s /usr/bin/python3 /usr/bin/python

# Install PHP extensions for MySQL
RUN docker-php-ext-install mysqli pdo pdo_mysql

# Install MongoDB PHP extension
RUN pecl install mongodb && docker-php-ext-enable mongodb

# Create a virtual environment and install Python packages
RUN python3 -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install pymongo pymysql

# Enable Apache mod_rewrite
RUN a2enmod rewrite

# Configure Apache document root
ENV APACHE_DOCUMENT_ROOT /var/www/html
RUN sed -ri -e 's!/var/www/html!${APACHE_DOCUMENT_ROOT}!g' /etc/apache2/sites-available/*.conf
RUN sed -ri -e 's!/var/www/!${APACHE_DOCUMENT_ROOT}!g' /etc/apache2/apache2.conf /etc/apache2/conf-available/*.conf
