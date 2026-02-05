# log_module.py

import structlog
from structlog.processors import CallsiteParameter

# ANSI Colors
COLORS = {
    'ERROR': '\033[38;5;1m',     # red
    'WARNING': '\033[38;5;179m', # orange
    'INFO': '\033[38;5;157m',    # green
    'DEBUG': '\033[36m'          # blue
}

# Additional colors
blue = '\033[38;5;153m'
deep_blue = '\033[38;5;60m'
gray = '\033[38;5;59m'
white = '\033[37m'
RESET = '\033[0m'

def custom_renderer(_, __, event_dict):
    timestamp = event_dict.get('timestamp', '')
    level = event_dict.get('level', 'INFO').upper()
    event = event_dict.get('event', '')
    
    # File info
    filename = event_dict.get('filename', '')
    lineno = event_dict.get('lineno', '')
    
    # Formate file
    file_info = ''
    if filename:
        # Додаємо ім'я файлу у блакитному
        file_info += f'{blue}{filename}{RESET}'
        
        if lineno:
            # Додаємо білу двокрапку та номер рядка світло-сірим
            file_info += f'{white} {deep_blue}{lineno}{RESET}: '
        
    # Колір для рівня логування
    level_color = COLORS.get(level, RESET)
    
    # Форматуємо повний рядок
    return f"{gray}{timestamp} {RESET}[{level_color}{level}{RESET}] {file_info}{event}"

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="%d %b '%y [%H:%M:%S]"),
        structlog.processors.add_log_level,
        structlog.processors.CallsiteParameterAdder(
            parameters=[
                CallsiteParameter.FILENAME,
                CallsiteParameter.LINENO
            ]
        ),
        structlog.processors.StackInfoRenderer(),
        custom_renderer,
    ],
    wrapper_class=structlog.BoundLogger,
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)

log = structlog.get_logger()