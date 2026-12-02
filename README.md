# Vestir

Vestir is a single-user Android application that recommends an outfit for the day. The user adds clothing photos, receives clothing classifications, and gets outfit recommendations based on their wardrobe, weather, and calendar events.

## Building and running

### Requirements

- Qt 6.10 or later (Quick, Quick Controls 2, Multimedia, Network)
- CMake 3.16 or later and a C++20 compiler (MinGW on Windows)
- Python 3.14 on your PATH. CMake uses it at configure time to create `python/.venv_build`.
- For Android builds: Android SDK and NDK 27.2.12479018

### Desktop (command line, Windows PowerShell)

The first build needs internet access and takes several minutes. Adjust the Qt and Python paths to match your install.

```powershell
git clone https://github.com/Pranjal-Sharma165/vestir.git
cd vestir
$py = "$env:LOCALAPPDATA\Programs\Python\Python314"
$env:PATH = "C:\Qt\Tools\CMake_64\bin;C:\Qt\Tools\Ninja;C:\Qt\Tools\mingw1310_64\bin;C:\Qt\6.12.0\mingw_64\bin;$py;$env:PATH"
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DCMAKE_PREFIX_PATH="C:/Qt/6.12.0/mingw_64"
cmake --build build --target appVestir
.\build\appVestir.exe
```

- Exit code `-1073741515` or `0xC0000135` in hex means Python 3.14 or the Qt DLLs are not on `PATH`. See reference link here: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-erref/596a1078-e883-4972-9bbc-49e60bebca55.

### Android

1. Open `CMakeLists.txt` in Qt Creator.
2. Select the Android kit for **arm64-v8a**.
3. Connect an arm64 phone or start an arm64 emulator, then build and deploy.

## Known issues and limitations

- Available only on Android ARMv8, x64 Windows, and x64 Linux.
- There is a bug on Windows builds where the app will hang for 15-60 seconds on startup due to the model weights being loaded. On Linux and Android, the weights are loaded on a background thread, but for some reason on Windows this blocks the UI thread.
- The model does not take into account the user's history of rejected outfits.
- The mobile app cannot display .webp images, and is not guaranteed to display other image formats other than JPEG (due to limitations in different devices' built-in image decoding capabilities)


## How it works

1. **Closet** - Add clothing using the camera or gallery. The embedded ML component classifies the image by category, sub-category, colour, and formality.
2. **Recommendations** - The app combines wardrobe items with cached weather and calendar information, then generates and ranks outfits.
3. **Calendar** - Import events from an iCal (`.ics`) link. Each event title is mapped to an event type (school, work, party, hangout or gym) and given a dress code, which the recommender uses to match outfit formality.
4. **History** - View outfits that the user has chosen.
5. **Settings** - Configure the weather location and calendar connection.

## High-Level Architecture

```
+--------------------+
| QML user interface |
+--------------------+
          |
          |
   +-------------+
   | C++ backend |
   |             | -- Open-Meteo weather API
   |             | -- User calendar iCal API
   |             | -- local SQLite database and photo storage
   +-------------+
          |
          |
+----------------------------------------+
| Embedded Python Interpreter (Python.h) |
|   FashionCLIP image classification     | 
|   Outfit recommender                   | 
|   Event title formality detector       | 
+----------------------------------------+
```

The application is built with Qt 6, C++20, QML, and SQLite.
- The database is initialized from `src/database/schema.sql`.
- Photos are stored in the user's local data directory (different depending on OS).
- ML code runs locally inside the application through the `MlClient` class in the C++ backend. The class calls functions defined in the external header file `Python.h` to initialize the Python interpreter and call functions from our Python ML code.

## Project structure

```
.
├── ai                          # Classifier evaluation results (CSV files)
├── android                     # Android manifest, Gradle files, OpenSSL libraries
├── cmake
│   └── EmbedPython.cmake       # Embedded Python and FashionCLIP build setup
├── python                      # Embedded Python and ML code
│   ├── ai
│   │   ├── classifier          # Clothing image classification
│   │   └── recommendation2     # Event mapper and outfit ranking
│   ├── tests                   # Python/ML tests
│   └── export_fashionclip.py   # Exports FashionCLIP to ONNX assets
├── src
│   ├── backend                 # Database, repositories, services and MlClient
│   ├── database                # SQLite schema
│   ├── model                   # C++ QObject models exposed to QML
│   │   ├── helpers             # Camera and image-recognition helpers
│   │   └── pages               # Page models
│   └── view                    # QML pages and reusable components
├── tests                       # C++ backend tests
└── CMakeLists.txt              # Main CMake configuration
```

## Python and ML

See [The README for the Python sub-project](python/README.md) for more information. Additionally, there are READMEs for the classifier and recommender in the sub-project:
- [Classifier README](python/ai/classifier/README.md)
- [Recommender README](/python/ai/recommendation2/README.md)

## Testing

Tests run automatically with GitHub Actions. They start on every push to `main` or `ci-tests` and on every pull request into `main`. To run one by hand, open the **Actions** tab on GitHub, pick the workflow on the left, then choose **Run workflow**. To see results, open the **Checks** tab of a pull request.

There are two workflows in `.github/workflows`:

- **C++ Tests** (`cpp-tests.yml`) tests the backend.
  - It builds the backend test programs in `tests/` and runs them with CTest.
  - The unit tests cover the database, repositories, weather, calendar, photo store and recommendation service.
  - `test_mlclient_integration` runs the real embedded ML on the sample photos in `tests/test_images`.
- **Python Tests** (`python-tests.yml`) tests the ML code in `python/`.
  - It runs the fast classifier and recommender tests with pytest.
  - The slower tests with real model weights run every week, or when you start the workflow by hand with the real-model option ticked.
