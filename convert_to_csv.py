#!/usr/bin/env python3
"""
distances.jsonをCSV形式に変換する簡単なスクリプト
uv run python convert_to_csv.py で実行
"""

import json
import csv
from pathlib import Path


def main():
    """JSONをCSVに変換するメイン処理"""
    # ファイルパスを設定
    project_root = Path(__file__).parent
    input_file = project_root / "outputs" / "distances.json"
    output_file = project_root / "outputs" / "distances.csv"
    
    try:
        # JSONファイルを読み込み
        print(f"読み込み中: {input_file}")
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # CSVファイルに書き込み
        print(f"CSV変換中: {output_file}")
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # ヘッダー行を書き込み (正しい名前)
            writer.writerow(['case_number', 'sample_length', 'reference_length', 'distance'])
            
            # データを case_number でソートして書き込み
            sorted_cases = sorted(data.items(), key=lambda x: x[1]['case_number'])
            
            for case_key, case_data in sorted_cases:
                writer.writerow([
                    case_data['case_number'],
                    case_data['sample_length'],
                    case_data['reference_length'],
                    case_data['distance']
                ])
        
        print(f"✅ 変換完了!")
        print(f"   出力ファイル: {output_file}")
        print(f"   変換されたケース数: {len(data)}")
        
        # 最初の数行を表示
        print("\n📋 出力内容のプレビュー:")
        with open(output_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for i, line in enumerate(lines[:6]):  # ヘッダー + 5行
                print(f"   {line.strip()}")
            if len(lines) > 6:
                print(f"   ... (全{len(lines)-1}行のデータ)")
        
    except FileNotFoundError:
        print(f"❌ エラー: ファイルが見つかりません: {input_file}")
    except json.JSONDecodeError as e:
        print(f"❌ エラー: JSONファイルの解析に失敗: {e}")
    except Exception as e:
        print(f"❌ エラー: 変換中に問題が発生: {e}")


if __name__ == "__main__":
    main()