# Phân tích file scenes.txt của TransNetV2

def analyze_scenes(file_path):
    """Phân tích file scenes.txt"""
    scenes = []
    
    # Đọc file
    with open(file_path, 'r') as f:
        for line in f:
            start, end = map(int, line.strip().split())
            duration = end - start + 1  # +1 vì bao gồm cả frame cuối
            scenes.append({
                'start': start,
                'end': end,
                'duration': duration,
                'duration_seconds': duration / 30.0  # Giả định 30 FPS
            })
    
    # Thống kê
    durations = [scene['duration'] for scene in scenes]
    duration_seconds = [scene['duration_seconds'] for scene in scenes]
    
    print(f"📊 THỐNG KÊ SCENES")
    print(f"==================")
    print(f"Tổng số scenes: {len(scenes)}")
    print(f"Tổng số frames: {max(scene['end'] for scene in scenes) + 1}")
    print(f"Độ dài video: {max(scene['end'] for scene in scenes) + 1} frames (~{(max(scene['end'] for scene in scenes) + 1)/30:.1f} giây)")
    print(f"")
    
    print(f"📏 ĐỘ DÀI SCENES")
    print(f"=================")
    print(f"Scene ngắn nhất: {min(durations)} frames ({min(duration_seconds):.2f} giây)")
    print(f"Scene dài nhất: {max(durations)} frames ({max(duration_seconds):.2f} giây)")
    print(f"Độ dài trung bình: {sum(durations)/len(durations):.1f} frames ({sum(duration_seconds)/len(duration_seconds):.2f} giây)")
    print(f"")
    
    # Phân loại theo độ dài
    short_scenes = [s for s in scenes if s['duration'] <= 30]  # <= 1 giây
    medium_scenes = [s for s in scenes if 30 < s['duration'] <= 90]  # 1-3 giây
    long_scenes = [s for s in scenes if s['duration'] > 90]  # > 3 giây
    
    print(f"🎬 PHÂN LOẠI SCENES")
    print(f"===================")
    print(f"Scenes ngắn (≤1s): {len(short_scenes)} scenes ({len(short_scenes)/len(scenes)*100:.1f}%)")
    print(f"Scenes trung bình (1-3s): {len(medium_scenes)} scenes ({len(medium_scenes)/len(scenes)*100:.1f}%)")
    print(f"Scenes dài (>3s): {len(long_scenes)} scenes ({len(long_scenes)/len(scenes)*100:.1f}%)")
    print(f"")
    
    # Top 5 scenes dài nhất
    scenes_sorted = sorted(scenes, key=lambda x: x['duration'], reverse=True)
    print(f"🏆 TOP 5 SCENES DÀI NHẤT")
    print(f"========================")
    for i, scene in enumerate(scenes_sorted[:5]):
        print(f"{i+1}. Frame {scene['start']}-{scene['end']}: {scene['duration']} frames ({scene['duration_seconds']:.2f}s)")
    
    print(f"")
    
    # Top 5 scenes ngắn nhất
    scenes_sorted_short = sorted(scenes, key=lambda x: x['duration'])
    print(f"⚡ TOP 5 SCENES NGẮN NHẤT")
    print(f"=========================")
    for i, scene in enumerate(scenes_sorted_short[:5]):
        print(f"{i+1}. Frame {scene['start']}-{scene['end']}: {scene['duration']} frames ({scene['duration_seconds']:.2f}s)")

if __name__ == "__main__":
    analyze_scenes("C:/Itoni/CS336/shot_boundary/data/L26_V124.mp4.scenes.txt")