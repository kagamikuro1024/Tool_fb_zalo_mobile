import asyncio
import logging
import random
from util import *

async def watch_story(driver, duration=random.uniform(60, 90)):
    """
    Story mặc định ở trên đầu trang
    """
    log_message("Bắt đầu watch story")
    # Về đầu trang
    await go_to_home_page(driver)
    await asyncio.sleep(random.uniform(5,7))
    # Tìm story
    story_item = await my_find_element(driver, {("xpath", '//android.widget.Button[contains(@content-desc, "Tin của ")]')})
    if story_item == None:
        log_message("Không thể tìm được story", logging.ERROR)
        return
    story_item.click()
    log_message("Xem story")

    # Kiểm tra có hiện box xác nhận không
    ok = await my_find_element(driver, {("text", "OK")})
    if ok:
        ok.click()
        await asyncio.sleep(random.uniform(3,4))
    await asyncio.sleep(duration)
    
    log_message("Xem story chán rồi, té thôi")

    # Thoát trang story
    driver.press("back")
    log_message("Đã thoát trang story")

async def watch_reels(driver, duration=random.randint(2700,3600)):
    """
    Lướt để tìm reels rồi bấm xem các video liên quan đến tuyển dụng
    """
    log_message("Bắt đầu watch reels tuyển dụng")
    # Về đầu trang
    await go_to_home_page(driver)
    await asyncio.sleep(random.uniform(5,7))
    
    # Danh sách từ khóa tuyển dụng
    recruitment_keywords = [
        "tuyển dụng",
        "việc làm", 
        "ngành nghề",
        "ngành học",
        "nhân sự",
        "nhân viên",
        "tìm việc",
        "tuyển sinh",
        "cơ hội nghề nghiệp"
    ]
    
    reel_selectors = [
        # Samsung selectors 
        ("description", "Reels, Tab 3/6"),                                           
        ("descriptionContains", "Reels, Tab"),                                          
        
        # Xiaomi selectors  
        ("xpath", '//android.widget.Button[contains(@content-desc, "Xem thước phim")]'),
        
        # Khác 
        ("textContains", "Reels"),                                                 
        ("descriptionContains", "reel"),                                               
    ]
    
    # Tìm Reels
    reel_item = None
    log_message("Đang tìm nút Reels...")
        
    # Thử từng selector
    for i, selector in enumerate(reel_selectors):
        try:
            if selector[0] == "description":
                reel_item = driver(description=selector[1])
                if reel_item.exists:
                    break
                        
            elif selector[0] == "descriptionContains":
                reel_item = driver(descriptionContains=selector[1])
                if reel_item.exists:
                    break
                        
            elif selector[0] == "xpath":
                reel_item = driver.xpath(selector[1])
                if reel_item.exists:
                    break
                        
            elif selector[0] == "textContains":
                reel_item = driver(textContains=selector[1])
                if reel_item.exists:
                    break
        except Exception as e:
            continue
            
    if reel_item is None or (hasattr(reel_item, 'exists') and not reel_item.exists):
        reel_item = await scroll_until_element_visible(driver, {("xpath", '//android.widget.Button[contains(@content-desc, "Xem thước phim")]')})
        if reel_item is None:
            log_message("Không tìm thấy nút Reels", logging.ERROR)
            return

    reel_item.click()
    log_message("Đã vào phần Reels")
    await asyncio.sleep(random.uniform(3,5))
    
    # Tìm và bấm nút tìm kiếm trong reels
    search_successful = False
    try:
        search_button = driver(description="Tìm kiếm")
        if search_button.exists:
            search_button.click()
            log_message("Đã bấm nút tìm kiếm trong Reels")
            await asyncio.sleep(random.uniform(2,4))
            
            # Tìm ô search để nhập text
            search_selectors = [
                ("className", "android.widget.EditText"),
                ("xpath", "//android.widget.EditText"),
                ("textContains", "Tìm kiếm"),
                ("descriptionContains", "search"),
                ("descriptionContains", "tìm kiếm")
            ]
            
            search_box = None
            for selector_type, selector_value in search_selectors:
                try:
                    if selector_type == "className":
                        search_box = driver(className=selector_value)
                    elif selector_type == "xpath":
                        search_box = driver.xpath(selector_value)
                    elif selector_type == "textContains":
                        search_box = driver(textContains=selector_value)
                    elif selector_type == "descriptionContains":
                        search_box = driver(descriptionContains=selector_value)
                    
                    if search_box and search_box.exists:
                        break
                except:
                    continue
            
            if search_box and search_box.exists:
                # Chọn từ khóa tuyển dụng ngẫu nhiên
                keyword = random.choice(recruitment_keywords)
                log_message(f"Nhập từ khóa tìm kiếm: {keyword}")
                
                # Bấm vào ô search và nhập text
                search_box.click()
                await asyncio.sleep(random.uniform(1,2))
                
                # Xóa text cũ nếu có
                search_box.clear_text()
                await asyncio.sleep(random.uniform(0.5,1))
                
                # Nhập từ khóa
                search_box.set_text(keyword)
                await asyncio.sleep(random.uniform(1,2))
                
                # Bấm enter hoặc tìm nút search
                driver.press("enter")
                await asyncio.sleep(random.uniform(3,5))
                log_message(f"Đã tìm kiếm với từ khóa: {keyword}")
                search_successful = True
            else:
                log_message("Không tìm thấy ô tìm kiếm")
                
        else:
            log_message("Không tìm thấy nút tìm kiếm")
    except Exception as e:
        log_message(f"Lỗi khi tìm kiếm: {e}", logging.WARNING)
    
    # Xem các video reels
    if search_successful:
        log_message("Bắt đầu xem video từ kết quả tìm kiếm")
        await _watch_search_results(driver, duration)
    else:
        log_message("Bắt đầu lướt reels thông thường")
        await _watch_normal_reels(driver, duration)
    
    # Thoát về màn hình chính
    await go_to_home_page(driver)
    log_message("Đã thoát về màn hình chính")

async def _watch_search_results(driver, total_duration):
    """
    Xem video từ kết quả tìm kiếm - click vào từng ô video riêng biệt
    """
    log_message("🔍 Đợi kết quả tìm kiếm tải xong...")
    await asyncio.sleep(random.uniform(3,5))
    
    # Kiểm tra có kết quả tìm kiếm không
    search_result_indicator = None
    try:
        # Tìm text indicator cho kết quả tìm kiếm
        search_indicators = [
            driver(textContains="trong video"),
            driver(textContains="video"),
            driver(textContains="kết quả")
        ]
        
        for indicator in search_indicators:
            if indicator.exists:
                search_result_indicator = indicator
                break
                
        if search_result_indicator:
            log_message("✅ Đã tìm thấy kết quả tìm kiếm")
        else:
            log_message("⚠️ Không thấy indicator kết quả tìm kiếm, tiếp tục anyway")
    except Exception as e:
        log_message(f"Lỗi khi kiểm tra kết quả tìm kiếm: {e}")
    
    # Danh sách các video để click (thử từ vị trí thấp trước)
    video_positions = [3, 4, 5, 6, 7, 8, 9, 10, 11]  # Từ vị trí 3 đến 11
    # Không shuffle để thử từ vị trí thấp trước
    
    time_watched = 0
    videos_group_watched = 0
    max_video_groups = 4  # Tối đa xem 4 cụm video
    
    log_message(f"🎬 Sẽ xem {max_video_groups} cụm video khác nhau")
    
    for i in range(max_video_groups):
        if time_watched >= total_duration:
            break
            
        video_pos = video_positions[i]
        log_message(f"🎯 Thử click vào video ở vị trí {video_pos}")
        
        video_clicked = await _click_video_at_position(driver, video_pos)
        
        if video_clicked:
            videos_group_watched += 1
            log_message(f"✅ Đã vào cụm video #{videos_group_watched}")
            
            # Xem 8-10 video trong cụm này
            group_duration = min(random.uniform(300, 600), total_duration - time_watched)  # 5-10 phút
            time_watched += await _watch_video_group(driver, group_duration)
            
            # Thoát ra để click vào video khác
            log_message("🔙 Thoát khỏi cụm video để xem cụm khác")
            await _exit_to_search_results(driver)
            await asyncio.sleep(random.uniform(2,4))
        else:
            log_message(f"❌ Không thể click vào video ở vị trí {video_pos}")
    
    if videos_group_watched == 0:
        log_message("❌ Không click được video nào, thử fallback")
        await _fallback_watch_any_content(driver)
        # Nếu vẫn không được thì xem reels thông thường
        await _watch_normal_reels(driver, max(60, total_duration - time_watched))

async def _click_video_at_position(driver, position):
    """
    Click vào video ở vị trí cụ thể trong grid - thử nhiều cách
    """
    log_message(f"🎯 Thử click vào video ở vị trí {position}")
    
    # Danh sách các selector khác nhau để thử (ưu tiên ImageView và ViewGroup lớn)
    video_selectors = [
        # ImageView trong StaggeredGridLayoutManager (có khả năng là thumbnail cao)
        f"//androidx.recyclerview.widget.StaggeredGridLayoutManager/android.view.ViewGroup[{position}]/android.widget.ImageView",
        f"//androidx.recyclerview.widget.StaggeredGridLayoutManager/android.view.ViewGroup[{position}]/android.widget.ImageView[@clickable='true']",
        
        # ViewGroup trong StaggeredGridLayoutManager
        f"//androidx.recyclerview.widget.StaggeredGridLayoutManager/android.view.ViewGroup[{position}]",
        
        # ImageView trong RecyclerView
        f"(//androidx.recyclerview.widget.RecyclerView//android.widget.ImageView)[{position}]",
        f"(//androidx.recyclerview.widget.RecyclerView//android.widget.ImageView[@clickable='true'])[{max(1, position-2)}]",
        
        # ViewGroup clickable trong RecyclerView
        f"(//androidx.recyclerview.widget.RecyclerView//android.view.ViewGroup[@clickable='true'])[{max(1, position-2)}]",
        
        # RecyclerView với resource-id cụ thể
        f"(//androidx.recyclerview.widget.RecyclerView[@resource-id='com.facebook.katana:id/search_results_recycler_view']//android.widget.ImageView)[{position}]",
        f"(//androidx.recyclerview.widget.RecyclerView[@resource-id='com.facebook.katana:id/search_results_recycler_view']//android.view.ViewGroup)[{position}]",
        
        # FrameLayout (có thể chứa video)
        f"(//android.widget.FrameLayout//android.widget.ImageView[@clickable='true'])[{max(1, position-2)}]",
        f"(//android.widget.FrameLayout//android.view.ViewGroup[@clickable='true'])[{max(1, position-2)}]",
        
        # Fallback với position thấp hơn
        f"//androidx.recyclerview.widget.StaggeredGridLayoutManager/android.view.ViewGroup[{max(3, position-2)}]/android.widget.ImageView",
        f"//androidx.recyclerview.widget.StaggeredGridLayoutManager/android.view.ViewGroup[{max(3, position-1)}]/android.widget.ImageView",
    ]
    
    # Thử từng selector
    for i, selector in enumerate(video_selectors):
        try:
            log_message(f"Thử selector {i+1}: {selector}")
            video_element = driver.xpath(selector)
            
            if video_element.exists:
                # Kiểm tra bounds để đảm bảo element hiển thị và đủ lớn
                bounds = video_element.info.get('bounds', {})
                if bounds:
                    height = bounds.get('bottom', 0) - bounds.get('top', 0)
                    width = bounds.get('right', 0) - bounds.get('left', 0)
                    
                    # Kiểm tra element có đủ lớn để là video thumbnail không (ít nhất 50x50)
                    if height < 50 or width < 50:
                        log_message(f"⚠️ Element quá nhỏ (w:{width}, h:{height}), bỏ qua: {selector}")
                        continue
                        
                    log_message(f"✅ Tìm thấy element với bounds: {bounds} (w:{width}, h:{height})")
                    video_element.click()
                    log_message(f"🔄 Click element, kiểm tra có vào video không...")
                    await asyncio.sleep(random.uniform(3,5))
                    
                    # Kiểm tra có vào được video không bằng cách tìm UI của video player
                    video_indicators = [
                        # Các element thường có trong video player
                        driver.xpath("//android.widget.SeekBar"),  # Progress bar
                        driver.xpath("//*[contains(@content-desc, 'video')]"),  # Video description
                        driver.xpath("//*[contains(@content-desc, 'pause')]"),  # Pause button
                        driver.xpath("//*[contains(@content-desc, 'play')]"),   # Play button
                        driver.xpath("//android.widget.VideoView"),  # Video view
                        # Kiểm tra không còn RecyclerView (tức đã ra khỏi grid)
                        not driver.xpath("//androidx.recyclerview.widget.RecyclerView").exists
                    ]
                    
                    in_video_mode = any(indicator.exists if hasattr(indicator, 'exists') else indicator for indicator in video_indicators)
                    
                    if in_video_mode:
                        log_message(f"✅ Click thành công và đã vào video với selector: {selector}")
                        return True
                    else:
                        log_message(f"❌ Click nhưng chưa vào video, thử selector khác...")
                        # Thử back về trạng thái cũ
                        driver.press("back")
                        await asyncio.sleep(1)
                else:
                    log_message(f"⚠️ Element tồn tại nhưng không có bounds: {selector}")
            else:
                log_message(f"❌ Element không tồn tại: {selector}")
                
        except Exception as e:
            log_message(f"❌ Lỗi với selector {selector}: {e}")
            continue
    
    # Nếu không click được, thử dump hierarchy để debug
    log_message("🔍 Không click được, dump hierarchy để debug...")
    try:
        hierarchy = driver.dump_hierarchy()
        # Tìm tất cả ViewGroup clickable
        import re
        clickable_groups = re.findall(r'<android\.view\.ViewGroup[^>]*clickable="true"[^>]*>', hierarchy)
        log_message(f"🔍 Tìm thấy {len(clickable_groups)} ViewGroup clickable")
        
        staggered_groups = re.findall(r'StaggeredGridLayoutManager[^>]*>', hierarchy)
        log_message(f"🔍 Tìm thấy {len(staggered_groups)} StaggeredGridLayoutManager")
        
        # Thử click vào bất kỳ ViewGroup clickable nào có kích thước hợp lý
        if len(clickable_groups) > 0:
            try:
                # Thử tìm ViewGroup clickable có kích thước lớn
                large_clickable = driver.xpath("//android.view.ViewGroup[@clickable='true' and @bounds]")
                if large_clickable.exists:
                    for i in range(min(3, large_clickable.count)):  # Thử tối đa 3 element
                        element = large_clickable[i]
                        bounds = element.info.get('bounds', {})
                        if bounds:
                            height = bounds.get('bottom', 0) - bounds.get('top', 0)
                            width = bounds.get('right', 0) - bounds.get('left', 0)
                            
                            if height >= 100 and width >= 100:  # Element đủ lớn
                                log_message(f"✅ Thử click ViewGroup lớn (w:{width}, h:{height})")
                                element.click()
                                await asyncio.sleep(random.uniform(3,5))
                                
                                # Kiểm tra có vào video không
                                if not driver.xpath("//androidx.recyclerview.widget.RecyclerView").exists:
                                    log_message("🎥 Đã vào chế độ video từ fallback")
                                    return True
                                else:
                                    log_message("❌ Vẫn trong grid, thử element khác")
                                    continue
                
                # Nếu không có element lớn, thử element clickable đầu tiên
                any_clickable = driver.xpath("(//android.view.ViewGroup[@clickable='true'])[1]")
                if any_clickable.exists:
                    any_clickable.click()
                    log_message("✅ Click thành công vào ViewGroup clickable đầu tiên")
                    await asyncio.sleep(random.uniform(3,5))
                    return True
            except Exception as e:
                log_message(f"❌ Lỗi click ViewGroup clickable: {e}")
                
    except Exception as e:
        log_message(f"❌ Lỗi dump hierarchy: {e}")
    
    # Thử scroll để tìm thêm video
    log_message(f"🔍 Thử scroll để tìm video ở vị trí {position}")
    for scroll_attempt in range(2):
        await nature_scroll(driver, isFast=False)
        await asyncio.sleep(random.uniform(2,3))
        
        # Thử lại một số selector chính sau khi scroll
        retry_selectors = video_selectors[:5]  # Chỉ thử 5 selector đầu
        for selector in retry_selectors:
            try:
                video_element = driver.xpath(selector)
                if video_element.exists:
                    video_element.click()
                    log_message(f"✅ Click thành công sau scroll: {selector}")
                    await asyncio.sleep(random.uniform(3,5))
                    return True
            except:
                continue
    
    log_message(f"❌ Hoàn toàn không thể click vào video ở vị trí {position}")
    return False

async def _watch_video_group(driver, group_duration):
    """
    Xem một cụm video (8-10 video) trong thời gian cho phép
    """
    log_message(f"🎥 Bắt đầu xem cụm video trong {group_duration:.1f}s")
    
    time_watched = 0
    videos_in_group = 0
    target_videos = random.randint(8, 10)
    
    while time_watched < group_duration and videos_in_group < target_videos:
        # Xem video hiện tại
        watch_time = random.uniform(15, 35)  # Xem mỗi video 15-35 giây
        actual_watch_time = min(watch_time, group_duration - time_watched)
        
        log_message(f"📹 Xem video #{videos_in_group + 1}/{target_videos} trong {actual_watch_time:.1f}s")
        await asyncio.sleep(actual_watch_time)
        
        time_watched += actual_watch_time
        videos_in_group += 1
        
        # Nếu chưa đủ video và còn thời gian, lướt sang video tiếp theo
        if videos_in_group < target_videos and time_watched < group_duration:
            await nature_scroll(driver, isFast=True)
            await asyncio.sleep(random.uniform(1,2))
            log_message("⬆️ Chuyển sang video tiếp theo trong cụm")
    
    log_message(f"✅ Hoàn thành cụm video: {videos_in_group} video trong {time_watched:.1f}s")
    return time_watched

async def _exit_to_search_results(driver):
    """
    Thoát khỏi chế độ xem video về màn hình kết quả tìm kiếm
    """
    max_back_attempts = 3
    for attempt in range(max_back_attempts):
        try:
            driver.press("back")
            await asyncio.sleep(random.uniform(1,2))
            
            # Kiểm tra đã về màn hình search results chưa
            search_indicators = [
                driver(textContains="trong video"),
                driver(textContains="kết quả"),
                driver(resourceId="com.facebook.katana:id/search_results_recycler_view")
            ]
            
            for indicator in search_indicators:
                if indicator.exists:
                    log_message(f"✅ Đã thoát về màn hình kết quả tìm kiếm (attempt {attempt + 1})")
                    return True
                    
        except Exception as e:
            log_message(f"Lỗi khi thoát (attempt {attempt + 1}): {e}")
    
    log_message("⚠️ Không chắc chắn đã thoát về màn hình tìm kiếm")
    return False

async def _watch_fullscreen_videos(driver, total_duration):
    """
    Xem video trong chế độ fullscreen (sau khi đã click vào video)
    """
    log_message("🎬 Bắt đầu xem video fullscreen")
    time_watched = 0
    videos_watched = 0
    
    while time_watched < total_duration:
        # Xem video hiện tại
        watch_time = random.uniform(10, 30)
        log_message(f"🎥 Đang xem video #{videos_watched + 1} trong {watch_time:.1f}s")
        await asyncio.sleep(watch_time)
        time_watched += watch_time
        videos_watched += 1
        
        # Sau 8-10 video, ra ngoài xem video khác
        if videos_watched >= random.randint(8, 10):
            log_message("🔄 Đã xem đủ video, ra ngoài để xem video khác")
            driver.press("back")
            await asyncio.sleep(random.uniform(2,3))
            
            # Tìm và click vào video khác
            await _find_and_click_another_video(driver)
            videos_watched = 0  # Reset counter
        else:
            # Lướt sang video tiếp theo
            await nature_scroll(driver, isFast=True)
            log_message("⬆️ Chuyển sang video tiếp theo")
            await asyncio.sleep(random.uniform(1,2))

async def _find_and_click_another_video(driver):
    """
    Tìm và click vào video khác sau khi thoát fullscreen
    (Hàm này giờ được thay thế bởi logic trong _watch_search_results)
    """
    log_message("🔍 Tìm video khác để xem...")
    await asyncio.sleep(random.uniform(2,3))
    
    # Thử click vào video khác trong grid (từ vị trí 3 trở đi)
    video_positions = list(range(3, 10))
    random.shuffle(video_positions)
    
    for pos in video_positions[:3]:  # Chỉ thử 3 vị trí
        if await _click_video_at_position(driver, pos):
            return True
    
    log_message("❌ Không tìm được video mới để click")
    return False

async def _watch_normal_reels(driver, total_duration):
    """
    Xem reels thông thường (lướt feed)
    """
    log_message("📱 Bắt đầu lướt reels thông thường")
    time_watched = 0
    
    while time_watched < total_duration:
        await nature_scroll(driver, isFast=True)
        log_message("⬇️ Lướt sang video tiếp theo")
        watch_time = random.uniform(10, 30)
        time_watched += watch_time
        await asyncio.sleep(watch_time)

async def _fallback_watch_any_content(driver):
    """
    Fallback khi không tìm được video để click - thử xem bất cứ content nào có thể
    """
    log_message("🔄 Fallback: Thử tìm và click bất cứ content nào có thể")
    
    # Thử dump hierarchy để xem có gì
    try:
        hierarchy = driver.dump_hierarchy()
        log_message("📋 Đã dump hierarchy để phân tích")
        
        # Tìm tất cả element có thể click
        import re
        clickable_elements = re.findall(r'<[^>]*clickable="true"[^>]*>', hierarchy)
        log_message(f"🔍 Tìm thấy {len(clickable_elements)} element có thể click")
        
        # Thử click vào các element khác nhau
        fallback_selectors = [
            "//android.widget.ImageView[@clickable='true']",  # Image/thumbnail
            "//android.view.ViewGroup[@clickable='true']",    # ViewGroup clickable
            "//android.widget.FrameLayout[@clickable='true']", # FrameLayout
            "(//android.widget.TextView[@clickable='true'])[1]", # Text clickable
        ]
        
        for selector in fallback_selectors:
            try:
                element = driver.xpath(selector)
                if element.exists:
                    log_message(f"✅ Thử click fallback: {selector}")
                    element.click()
                    await asyncio.sleep(random.uniform(3, 5))
                    
                    # Xem có vào được chế độ video không
                    await asyncio.sleep(2)
                    if not driver.xpath("//androidx.recyclerview.widget.RecyclerView").exists:
                        log_message("🎥 Có thể đã vào chế độ video, xem một chút")
                        await asyncio.sleep(random.uniform(30, 60))
                        driver.press("back")
                        return True
            except Exception as e:
                log_message(f"❌ Lỗi fallback selector {selector}: {e}")
                continue
        
        # Nếu vẫn không được, thử lướt và xem
        log_message("📱 Không click được gì, chỉ lướt và xem")
        for _ in range(5):
            await nature_scroll(driver, isFast=False)
            await asyncio.sleep(random.uniform(10, 20))
            
    except Exception as e:
        log_message(f"❌ Lỗi trong fallback: {e}")
    
    return False