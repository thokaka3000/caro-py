# CARO - Gomoku trên Terminal

Trò chơi Caro (Gomoku) 15x15 chạy trên terminal bằng Python, sử dụng thư viện `curses`.

## Tính năng

- Bàn cờ 15×15 tiêu chuẩn
- 2 chế độ: Người vs Người / Người vs Máy (AI)
- AI sử dụng Minimax + Alpha-Beta Pruning
- Điều khiển bằng phím mũi tên hoặc click chuột
- Hiển thị màu sắc: X (đỏ), O (xanh)
- Highlight nước thắng (5 liên tiếp)

## Cài đặt

### Yêu cầu

- Python 3.7+

### Windows

```bash
pip install windows-curses
```

### macOS / Linux

`curses` đã có sẵn, không cần cài thêm.

## Chạy

```bash
python caro.py
```

## Điều khiển

| Phím | Hành động |
|------|-----------|
| `↑↓←→` / `WASD` | Di chuyển cursor |
| `Enter` / `Space` | Đặt quân tại cursor |
| Click chuột trái | Đặt quân tại vị trí click |
| `R` | Chơi lại (khi game over) |
| `Q` | Thoát game |

## Luật chơi

- Người chơi X đi trước, O đi sau
- Người chơi nào đặt được **5 quân liên tiếp** theo hàng ngang, dọc hoặc chéo thì thắng
- Nếu bàn cờ đầy mà không ai thắng thì hòa

## Cấu trúc dự án

```
caro.py    # Toàn bộ source code (Board, AI, UI)
README.md  # File này
```
