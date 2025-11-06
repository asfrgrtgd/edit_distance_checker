#!/usr/bin/env python3
"""
distances.jsonをCSV形式に変換するプログラム
"""

import json
import csv
import sys
from pathlib import Path


def convert_json_to_csv(json_file_path: str, csv_file_path: str, format_type: str = "basic"):
    """
    JSONファイルをCSV形式に変換する
    
    Args:
        json_file_path: 入力JSONファイルのパス
        csv_file_path: 出力CSVファイルのパス
        format_type: 出力形式 ("basic" または "full")
    """
    try:
        # JSONファイルを読み込み
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # CSVファイルに書き込み
        with open(csv_file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            if format_type == "basic":
                # 基本形式: casenumber,sample_len,ref_ref
                writer.writerow(['casenumber', 'sample_len', 'ref_ref'])
                
                # データを case_number でソート
                sorted_cases = sorted(data.items(), key=lambda x: x[1]['case_number'])
                
                for case_key, case_data in sorted_cases:
                    writer.writerow([
                        case_data['case_number'],
                        case_data['sample_length'],
                        case_data['reference_length']  # ref_refとして出力
                    ])
            
            elif format_type == "full":
                # 完全形式: すべての情報を含む
                writer.writerow(['casenumber', 'distance', 'sample_len', 'ref_len'])
                
                # データを case_number でソート
                sorted_cases = sorted(data.items(), key=lambda x: x[1]['case_number'])
                
                for case_key, case_data in sorted_cases:
                    writer.writerow([
                        case_data['case_number'],
                        case_data['distance'],
                        case_data['sample_length'],
                        case_data['reference_length']
                    ])
        
        print(f"CSV形式への変換が完了しました: {csv_file_path}")
        print(f"変換されたケース数: {len(data)}")
        
    except FileNotFoundError:
        print(f"エラー: ファイルが見つかりません: {json_file_path}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"エラー: JSONファイルの解析に失敗しました: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"エラー: 変換中に問題が発生しました: {e}")
        sys.exit(1)


def main():
    """メイン関数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='distances.jsonをCSV形式に変換')
    parser.add_argument(
        '--input', '-i',
        default='outputs/distances.json',
        help='入力JSONファイルのパス (デフォルト: outputs/distances.json)'
    )
    parser.add_argument(
        '--output', '-o',
        default='outputs/distances.csv',
        help='出力CSVファイルのパス (デフォルト: outputs/distances.csv)'
    )
    parser.add_argument(
        '--format', '-f',
        choices=['basic', 'full'],
        default='basic',
        help='出力形式 (basic: casenumber,sample_len,ref_ref, full: すべての列)'
    )
    
    args = parser.parse_args()
    
    # プロジェクトルートからの相対パスを絶対パスに変換
    project_root = Path(__file__).parent.parent
    input_path = project_root / args.input
    output_path = project_root / args.output
    
    print(f"入力ファイル: {input_path}")
    print(f"出力ファイル: {output_path}")
    print(f"出力形式: {args.format}")
    print()
    
    convert_json_to_csv(str(input_path), str(output_path), args.format)


if __name__ == "__main__":
    main()