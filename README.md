# csv2ytm: Create YouTube Music Playlists from CSV files

**Created by Muhammet Ali AKBAK**

`csv2ytm` is a Python script that automates the creation of YouTube Music playlists from a CSV file containing a list of songs. It intelligently finds tracks, handles mismatches, and creates a new playlist for you with the matched songs.

---

## Features

- Reads a CSV file with song information.
- Automatically detects 'artist' and 'title' columns.
- Allows manual specification of artist and title column names via command-line arguments.
- Uses fuzzy string matching to find the best match for each song on YouTube Music.
- Creates a new playlist with the found tracks.
- Generates a `not_found.csv` file for any songs that could not be matched.
- Configurable options for fuzzy matching score, request delays, and retries.
- Detailed logging for monitoring the process.

## Prerequisites

- Python 3.11+

## Setup

1.  **Clone the repository or download the source code.**

2.  **Install the required Python packages:**

    ```bash
    pip install -r requirements.txt
    ```

3.  **Obtain your YouTube Music authentication headers.**

    This script requires you to be authenticated to create playlists on your behalf. Authentication is done via a `headers_auth.json` file. If this file is not found, the script will offer to guide you through the setup process automatically.

    **How to get `headers_auth.json` manually:**

    a. Open a new tab in a browser where you are logged into YouTube Music.
    b. Open the developer tools (usually by pressing `F12` or `Ctrl+Shift+I`).
    c. Go to the **Network** tab.
    d. Filter for `music.youtube.com` requests.
    e. Find a request to `browse` (e.g., by clicking on 'Explore' or 'Library' in the UI).
    f. In the request details, find the **Request Headers** section.
    g. Copy the entire block of request headers.
    h. Go to [this Replit tool](https://replit.com/@Sigma67/ytmusicapi-headers?v=1) and paste the headers into the text box.
    i. Click "Get JSON" and copy the resulting JSON output.
    j. Create a file named `headers_auth.json` in the same directory as the script and paste the JSON content into it.

    **Important:** This file contains sensitive authentication tokens. Do not share it with anyone. The `.gitignore` file is configured to prevent it from being accidentally committed to a Git repository.

## Usage

Run the script from your terminal. It will interactively ask for the CSV file path and the new playlist name.

```bash
python main.py
```

### Command-Line Arguments (Optional)

While the script is interactive, you can still use optional flags to specify column names and other settings:

-   `--artist-col`: (Optional) Name of the column containing the artist names. If not provided, the script will try to auto-detect it.
-   `--title-col`: (Optional) Name of the column containing the song titles. If not provided, the script will try to auto-detect it.
-   `--min-score`: (Optional) Minimum fuzzy match score (0-100) to consider a song a match. Default is 80.
-   `--delay`: (Optional) Delay in seconds between search requests to avoid rate-limiting. Default is 1 second.
-   `--retries`: (Optional) Number of retries for a failed request. Default is 3.

### Example with flags

If your CSV file `my_music.csv` has columns `Track` and `Band`:

```bash
python main.py --title-col "Track" --artist-col "Band"
```

## Output

-   A new playlist will be created in your YouTube Music account.
-   A `not_found.csv` file will be created in the script's directory if any songs could not be found.
-   A `csv2ytm.log` file will be created with detailed information about the script's execution.

---

# (Türkçe) csv2ytm: CSV Dosyalarından YouTube Music Çalma Listeleri Oluşturun

**Geliştiren: Muhammet Ali AKBAK**

`csv2ytm`, şarkı listesi içeren bir CSV dosyasından otomatik olarak YouTube Music çalma listeleri oluşturan bir Python betiğidir. Şarkıları akıllıca bulur, eşleşmeyenleri yönetir ve eşleşen şarkılarla sizin için yeni bir çalma listesi oluşturur.

---

## Özellikler

- Şarkı bilgilerini içeren bir CSV dosyasını okur.
- 'artist' ve 'title' sütunlarını otomatik olarak algılar.
- Komut satırı argümanları aracılığıyla sanatçı ve başlık sütun adlarının manuel olarak belirtilmesine olanak tanır.
- YouTube Music'teki her şarkı için en iyi eşleşmeyi bulmak amacıyla bulanık metin eşleştirme (fuzzy string matching) kullanır.
- Bulunan şarkılarla yeni bir çalma listesi oluşturur.
- Eşleştirilemeyen şarkılar için bir `not_found.csv` dosyası oluşturur.
- Bulanık eşleştirme puanı, istek gecikmeleri ve yeniden deneme sayıları için yapılandırılabilir seçenekler sunar.
- Süreci izlemek için ayrıntılı loglama yapar.

## Ön Gereksinimler

- Python 3.11+

## Kurulum

1.  **Projeyi klonlayın veya kaynak kodunu indirin.**

2.  **Gerekli Python paketlerini yükleyin:**

    ```bash
    pip install -r requirements.txt
    ```

3.  **YouTube Music kimlik doğrulama başlıklarınızı (authentication headers) alın.**

    Bu betik, sizin adınıza çalma listeleri oluşturabilmek için kimliğinizin doğrulanmasını gerektirir. Kimlik doğrulama, `headers_auth.json` adlı bir dosya aracılığıyla yapılır. Eğer bu dosya bulunamazsa, betik sizi otomatik olarak kurulum sürecine yönlendirecektir.

    **`headers_auth.json` dosyasını manuel olarak nasıl alabilirsiniz:**

    a. YouTube Music'te oturum açtığınız bir tarayıcıda yeni bir sekme açın.
    b. Geliştirici araçlarını açın (genellikle `F12` veya `Ctrl+Shift+I` tuşlarına basarak).
    c. **Network** (Ağ) sekmesine gidin.
    d. `music.youtube.com` istekleri için filtreleme yapın.
    e. `browse` isteğini bulun (örneğin, arayüzde 'Keşfet' veya 'Kitaplık' üzerine tıklayarak).
    f. İstek ayrıntılarında, **Request Headers** (İstek Başlıkları) bölümünü bulun.
    g. Tüm istek başlıkları bloğunu kopyalayın.
    h. [Bu Replit aracına](https://replit.com/@Sigma67/ytmusicapi-headers?v=1) gidin ve başlıkları metin kutusuna yapıştırın.
    i. "Get JSON" düğmesine tıklayın ve ortaya çıkan JSON çıktısını kopyalayın.
    j. Betikle aynı dizinde `headers_auth.json` adında bir dosya oluşturun ve JSON içeriğini bu dosyaya yapıştırın.

    **Önemli:** Bu dosya hassas kimlik doğrulama bilgileri içerir. Kimseyle paylaşmayın. `.gitignore` dosyası, bu dosyanın yanlışlıkla bir Git deposuna gönderilmesini önleyecek şekilde yapılandırılmıştır.

## Kullanım

Betiği terminalinizden çalıştırın. Size interaktif olarak CSV dosyasının yolunu ve yeni çalma listesinin adını soracaktır.

```bash
python main.py
```

### Komut Satırı Argümanları (İsteğe Bağlı)

Betik interaktif olmasına rağmen, sütun adlarını ve diğer ayarları belirtmek için isteğe bağlı argümanları kullanabilirsiniz:

-   `--artist-col`: (İsteğe bağlı) Sanatçı adlarını içeren sütunun adı. Belirtilmezse, betik otomatik olarak algılamaya çalışır.
-   `--title-col`: (İsteğe bağlı) Şarkı adlarını içeren sütunun adı. Belirtilmezse, betik otomatik olarak algılamaya çalışır.
-   `--min-score`: (İsteğe bağlı) Bir şarkının eşleşme olarak kabul edilmesi için minimum bulanık eşleştirme puanı (0-100). Varsayılan: 80.
-   `--delay`: (İsteğe bağlı) Hız sınırlamasını önlemek için istekler arasındaki saniye cinsinden gecikme. Varsayılan: 1 saniye.
-   `--retries`: (İsteğe bağlı) Başarısız bir istek için yeniden deneme sayısı. Varsayılan: 3.

### Argümanlarla Örnek Kullanım

Eğer `my_music.csv` dosyanızda `Track` ve `Band` sütunları varsa:

```bash
python main.py --title-col "Track" --artist-col "Band"
```

## Çıktı

-   YouTube Music hesabınızda yeni bir çalma listesi oluşturulacaktır.
-   Eğer bulunamayan şarkılar varsa, betiğin bulunduğu dizinde bir `not_found.csv` dosyası oluşturulacaktır.
-   Betiğin çalışması hakkında ayrıntılı bilgi içeren bir `csv2ytm.log` dosyası oluşturulacaktır.
