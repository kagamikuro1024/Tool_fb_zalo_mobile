import asyncio
import random
import logging
from typing import List, Optional

from util.my_utils import my_find_element, my_find_elements, nature_scroll
from util import log_message

async def accept_friends(driver) -> bool:
    """
    Chấp nhận tất cả lời mời kết bạn:
    1. Vào tab Bạn bè
    2. Tìm phần "Lời mời kết bạn"
    3. Bấm "Xem tất cả"
    4. Cuộn và chấp nhận hết lời mời
    """
    try:
        log_message("🤝 Bắt đầu chấp nhận lời mời kết bạn")
        
        # Bước 1: Vào tab Bạn bè
        log_message("📱 Đang mở tab Bạn bè...")
        friends_tab_locators = [
            ("desc", "Bạn bè, Tab 2/6"),
            ("desc", "Friends, Tab 2/6"),
            ("xpath", "//android.widget.FrameLayout[1]/android.widget.LinearLayout[1]/android.widget.FrameLayout[1]/android.widget.FrameLayout[1]/android.widget.LinearLayout[1]/android.widget.FrameLayout[1]/android.widget.LinearLayout[1]/android.widget.LinearLayout[1]/android.widget.FrameLayout[2]/android.widget.LinearLayout[1]/android.widget.FrameLayout[2]"),
            ("text", "Bạn bè"),
            ("text", "Friends"),
            ("desc", "Bạn bè"),
            ("desc", "Friends"),
            ("resourceId", "com.facebook.katana:id/bookmarks_tab"),
            ("xpath", "//*[contains(@content-desc, 'Bạn bè') and contains(@content-desc, 'Tab')]"),
            ("xpath", "//*[contains(@content-desc, 'Friends') and contains(@content-desc, 'Tab')]")
        ]
        
        tab = await my_find_element(driver, friends_tab_locators)
        if not tab:
            log_message("❌ Không tìm thấy tab Bạn bè", logging.ERROR)
            return False
            
        tab.click()
        await asyncio.sleep(3)
        log_message("✅ Đã mở tab Bạn bè")
        
        # Bước 2: Tìm phần "Lời mời kết bạn"
        log_message("🔍 Tìm phần 'Lời mời kết bạn'...")
        friend_request_locators = [
            ("text", "Lời mời kết bạn"),
            ("text", "Friend requests"),
            ("text", "Friend request"),
            ("text", "Lời mời"),
            ("xpath", "//*[contains(@text, 'Lời mời')]"),
            ("xpath", "//*[contains(@text, 'Friend request')]"),
            ("xpath", "//*[contains(@text, 'kết bạn')]"),
            ("desc", "Lời mời kết bạn"),
            ("desc", "Friend requests"),
        ]
        
        friend_request_section = await my_find_element(driver, friend_request_locators)
        if not friend_request_section:
            log_message("ℹ️ Không có lời mời kết bạn nào, thoát")
            return True  # Không có lời mời cũng coi như thành công
            
        log_message("✅ Tìm thấy phần 'Lời mời kết bạn'")
        
        # Bước 3: Tìm và bấm "Xem tất cả"
        log_message("👀 Tìm nút 'Xem tất cả'...")
        see_all_locators = [
            ("text", "Xem tất cả"),
            ("text", "See all"),
            ("text", "View all"),
            ("text", "Tất cả"),
            ("xpath", "//*[contains(@text, 'Xem tất cả')]"),
            ("xpath", "//*[contains(@text, 'See all')]"),
            ("xpath", "//*[contains(@text, 'View all')]"),
            ("desc", "Xem tất cả"),
            ("desc", "See all"),
            ("desc", "View all"),
        ]
        
        see_all_btn = await my_find_element(driver, see_all_locators)
        if not see_all_btn:
            log_message("⚠️ Không tìm thấy nút 'Xem tất cả', có thể đã ở trang danh sách")
        else:
            see_all_btn.click()
            await asyncio.sleep(3)
            log_message("✅ Đã bấm 'Xem tất cả'")
        
        # Bước 4: Cuộn và chấp nhận tất cả lời mời
        log_message("🔄 Bắt đầu chấp nhận lời mời kết bạn...")
        accepted_count = 0
        max_scrolls = 20  # Giới hạn số lần scroll để tránh vô hạn
        no_new_requests = 0  # Đếm số lần không tìm thấy request mới
        clicked_buttons = set()  # Theo dõi các nút đã click để tránh trùng lặp
        
        for scroll_attempt in range(max_scrolls):
            log_message(f"📜 Scroll attempt {scroll_attempt + 1}/{max_scrolls}")
            
            # Tìm tất cả nút "Chấp nhận" trên màn hình hiện tại
            accept_button_locators = [
                ("text", "Chấp nhận"),
                ("text", "Accept"),
                ("text", "Confirm"),
                ("text", "Xác nhận"),
                ("xpath", "//*[@text='Chấp nhận']"),
                ("xpath", "//*[@text='Accept']"),
                ("xpath", "//*[@text='Confirm']"),
                ("xpath", "//*[@text='Xác nhận']"),
                ("desc", "Chấp nhận"),
                ("desc", "Accept"),
                ("desc", "Confirm"),
                ("desc", "Xác nhận"),
            ]
            
            # Tìm tất cả nút chấp nhận
            accept_buttons = my_find_elements(driver, accept_button_locators)  # Bỏ await
            
            if not accept_buttons or len(accept_buttons) == 0:
                no_new_requests += 1
                log_message(f"🔍 Không tìm thấy nút chấp nhận (lần {no_new_requests})")
                
                # Nếu 3 lần liên tiếp không tìm thấy, có thể đã hết
                if no_new_requests >= 3:
                    log_message("✅ Có thể đã chấp nhận hết lời mời kết bạn")
                    break
                    
                # Scroll để tìm thêm
                await nature_scroll(driver, max_roll=1, isFast=False)
                await asyncio.sleep(random.uniform(2, 3))
                continue
            
            # Reset counter vì tìm thấy nút
            no_new_requests = 0
            log_message(f"🔍 Tìm thấy {len(accept_buttons)} nút chấp nhận")
            
            # Click vào từng nút chấp nhận
            buttons_clicked = 0
            for button in accept_buttons:
                try:
                    if button.exists:
                        # Tạo unique ID cho button dựa trên bounds để tránh click trùng
                        button_info = button.info
                        bounds = button_info.get('bounds', {})
                        button_id = f"{bounds.get('left', 0)}_{bounds.get('top', 0)}_{bounds.get('right', 0)}_{bounds.get('bottom', 0)}"
                        
                        if button_id in clicked_buttons:
                            log_message(f"⏭️ Bỏ qua nút đã click: {button_id}")
                            continue
                            
                        clicked_buttons.add(button_id)
                        button.click()
                        buttons_clicked += 1
                        accepted_count += 1
                        log_message(f"✅ Đã chấp nhận lời mời #{accepted_count} (bounds: {button_id})")
                        await asyncio.sleep(random.uniform(1.5, 3))  # Tăng thời gian chờ để UI cập nhật
                except Exception as e:
                    log_message(f"⚠️ Lỗi khi click nút chấp nhận: {e}")
                    continue
            
            if buttons_clicked > 0:
                log_message(f"📊 Đã chấp nhận {buttons_clicked} lời mời trong lần scroll này")
                # Đợi UI cập nhật sau khi chấp nhận
                await asyncio.sleep(random.uniform(3, 5))
                
                # Clear clicked_buttons periodically để handle UI refresh
                if len(clicked_buttons) > 50:
                    clicked_buttons.clear()
                    log_message("🔄 Đã clear danh sách nút đã click")
            else:
                # Không click được nút nào, có thể UI đã thay đổi
                log_message("⚠️ Không click được nút nào, UI có thể đã thay đổi")
            
            # Scroll xuống để tìm thêm lời mời
            await nature_scroll(driver, max_roll=1, isFast=False)
            await asyncio.sleep(random.uniform(2, 3))
        
        log_message(f"🎉 Hoàn thành! Đã chấp nhận tổng cộng {accepted_count} lời mời kết bạn")
        
        # Quay lại trang chủ
        driver.press("back")
        await asyncio.sleep(2)
        
        return True
        
    except Exception as e:
        log_message(f"❌ Lỗi khi chấp nhận lời mời kết bạn: {e}", logging.ERROR)
        return False

async def count_friend_requests(driver) -> int:
    """
    Đếm số lượng lời mời kết bạn mà không chấp nhận
    """
    try:
        log_message("🔢 Đang đếm số lời mời kết bạn...")
        
        # Vào tab Bạn bè
        friends_tab_locators = [
            ("desc", "Bạn bè, Tab 2/6"),
            ("desc", "Friends, Tab 2/6"),
            ("text", "Bạn bè"),
            ("text", "Friends"),
        ]
        
        tab = await my_find_element(driver, friends_tab_locators)
        if not tab:
            log_message("❌ Không tìm thấy tab Bạn bè")
            return 0
            
        tab.click()
        await asyncio.sleep(3)
        
        # Tìm phần lời mời kết bạn và số lượng
        friend_request_locators = [
            ("text", "Lời mời kết bạn"),
            ("text", "Friend requests"),
            ("xpath", "//*[contains(@text, 'Lời mời')]"),
        ]
        
        friend_request_section = await my_find_element(driver, friend_request_locators)
        if not friend_request_section:
            log_message("ℹ️ Không có lời mời kết bạn")
            return 0
        
        # Thử đếm từ text hoặc số hiển thị
        try:
            # Tìm số trong text (ví dụ: "Lời mời kết bạn 5")
            import re
            text = friend_request_section.get_text()
            numbers = re.findall(r'\d+', text)
            if numbers:
                count = int(numbers[0])
                log_message(f"📊 Tìm thấy {count} lời mời kết bạn")
                return count
        except:
            pass
        
        log_message("⚠️ Không thể đếm chính xác, ước tính có lời mời kết bạn")
        return 1  # Ít nhất có 1 nếu tìm thấy phần này
        
    except Exception as e:
        log_message(f"❌ Lỗi khi đếm lời mời: {e}")
        return 0

# Export functions
__all__ = [
    "accept_friends",
    "count_friend_requests",
]
