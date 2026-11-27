import math
import sys
import threading
import pygame
import serial

# --- AYARLAR ---
SERIAL_PORT = "COM4"
BAUD_RATE = 115200
L1 = 160
L2 = 130

# Seri Port Bağlantısı
try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
    ser.reset_input_buffer()
    print(f"{SERIAL_PORT} portuna bağlanıldı!")
except Exception as e:
    print(f"HATA: {SERIAL_PORT} açılamadı! Detay: {e}")
    sys.exit()

# Thread'ler arası ortak değişkenler ve kilit
theta1_deg = 90.0
theta2_deg = 0.0
veri_geldi = False
running = True
veri_kilidi = threading.Lock()


# --- 1. THREAD: Arka planda sadece STM32'yi dinler ---
def seri_port_oku():
    global theta1_deg, theta2_deg, veri_geldi
    while running:
        try:
            satir = ser.readline().decode("utf-8", errors="ignore").strip()
            if "," in satir:
                parcalar = satir.split(",")
                if len(parcalar) == 2:
                    yeni_aci1 = float(parcalar[0])
                    yeni_aci2 = float(parcalar[1])
                    with veri_kilidi:
                        theta1_deg = yeni_aci1
                        theta2_deg = yeni_aci2
                        veri_geldi = True
        except ValueError:
            pass
        except Exception:
            print("hqrqrrq")
            break


okuma_thread = threading.Thread(target=seri_port_oku, daemon=True)
okuma_thread.start()


# --- 2. THREAD (ANA): Sadece robot kolu ekrana çizer ---
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("STM32 2 Eklemli Robot Kol (Multithreaded)")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20, bold=True)

ORIGIN = (WIDTH // 2, HEIGHT // 2 + 120)

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    with veri_kilidi:
        aci1 = theta1_deg
        aci2 = theta2_deg
        durum = veri_geldi

    # İleri Kinematik (Açı -> Koordinat)
    t1 = math.radians(aci1)
    t2 = math.radians(aci2)

    x1 = ORIGIN[0] + L1 * math.cos(t1)
    y1 = ORIGIN[1] - L1 * math.sin(t1)

    x2 = x1 + L2 * math.cos(t1 + t2)
    y2 = y1 - L2 * math.sin(t1 + t2)

    # Çizim
    screen.fill((25, 28, 36))
    pygame.draw.line(
        screen,
        (80, 80, 90),
        (ORIGIN[0] - 100, ORIGIN[1]),
        (ORIGIN[0] + 100, ORIGIN[1]),
        4,
    )

    pygame.draw.line(screen, (66, 135, 245), ORIGIN, (x1, y1), 12)
    pygame.draw.line(screen, (46, 204, 113), (x1, y1), (x2, y2), 10)

    pygame.draw.circle(screen, (236, 240, 241), ORIGIN, 14)
    pygame.draw.circle(screen, (243, 156, 18), (int(x1), int(y1)), 10)
    pygame.draw.circle(screen, (231, 76, 60), (int(x2), int(y2)), 8)

    # Üst bilgi ve bağlantı durumu
    info_text = font.render(
        f"Eklem 1: {aci1:.1f}°   |   Eklem 2: {aci2:.1f}°",
        True,
        (255, 255, 255),
    )
    durum_yazi = "STM32 Verisi: Geliyor" if durum else "STM32 Verisi: Bekleniyor (Karttaki siyah RESET tusuna bas)"
    durum_renk = (46, 204, 113) if durum else (243, 156, 18)
    status_text = font.render(durum_yazi, True, durum_renk)

    screen.blit(info_text, (20, 20))
    screen.blit(status_text, (20, 50))

    pygame.display.flip()
    clock.tick(60)

okuma_thread.join(timeout=1.0)
ser.close()
pygame.quit()