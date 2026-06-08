import os
import base64
import urllib.parse
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DATASET_BASE_DIR = "collected_datasets"

# ==========================================================
# DATABASE UTAMA LENGKAP - SINKRON 100% DENGAN SELURUH CLASS ANDA
# ==========================================================
MARKETPLACE_DATABASE = {
    "rokok_sampoerna_mild": {
        "clean_name": "Rokok Sampoerna Mild 16",
        "tokopedia": { "price": 34500, "rating": 4.9, "shop": "Official Store Hub", "desc": "Produk terlaris Sampoerna Mild 16 original di Tokopedia.", "product_img": "https://images.unsplash.com/photo-1626806787426-5910811b6325?q=80&w=200&auto=format&fit=crop" },
        "shopee": { "price": 34200, "rating": 4.8, "shop": "Grosir Utama Sembako", "desc": "Komparasi instan Sampoerna Mild harga termurah grosir.", "product_img": "https://images.unsplash.com/photo-1626806787426-5910811b6325?q=80&w=200&auto=format&fit=crop" }
    },
    "saus_belibis_saus_cabe_extra_pedas": {
        "clean_name": "Saus Belibis Cabe Extra Pedas",
        "tokopedia": { "price": 18500, "rating": 5.0, "shop": "Sembako Jaya Utama", "desc": "Saus Cabe Dua Belibis Extra Pedas kemasan botol higienis.", "product_img": "https://images.unsplash.com/photo-1607305387299-a3d9611cd46f?q=80&w=200&auto=format&fit=crop" },
        "shopee": { "price": 18100, "rating": 4.9, "shop": "Distributor Belibis Official", "desc": "Sambal Dua Belibis Ekstra Pedas grosir termurah jaminan segar.", "product_img": "https://images.unsplash.com/photo-1607305387299-a3d9611cd46f?q=80&w=200&auto=format&fit=crop" }
    },
    "iphone16_basic": {
        "clean_name": "Apple iPhone 16 Resmi iBox",
        "tokopedia": { "price": 16499000, "rating": 5.0, "shop": "Apple Authorized Store", "desc": "iPhone 16 Varian Basic resmi TAM/iBox dengan Apple Intelligence.", "product_img": "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?q=80&w=200&auto=format&fit=crop" },
        "shopee": { "price": 16250000, "rating": 4.9, "shop": "Apple Flagship Shopee", "desc": "Promo garansi resmi Apple iPhone 16 1 Tahun, kirim instant aman.", "product_img": "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?q=80&w=200&auto=format&fit=crop" }
    },
    "m200_korek": {
        "clean_name": "Korek Gas Tokai M200 Original",
        "tokopedia": { "price": 3500, "rating": 4.9, "shop": "Agen Sembako Grosir", "desc": "Korek pemantik gas Tokai M200 original standar SNI anti bocor.", "product_img": "https://images.unsplash.com/photo-1562141989-c5c79ac8f576?q=80&w=200&auto=format&fit=crop" },
        "shopee": { "price": 3200, "rating": 4.9, "shop": "Grosir Tokai Murah", "desc": "Korek Tokai M200 eceran harga distributor termurah.", "product_img": "https://images.unsplash.com/photo-1562141989-c5c79ac8f576?q=80&w=200&auto=format&fit=crop" }
    },
    "botol_mineral_vit": {
        "clean_name": "Air Mineral VIT Botol 550ml",
        "tokopedia": { "price": 2800, "rating": 4.8, "shop": "Toko Sehat Sejahtera", "desc": "Air minum dalam kemasan botol VIT 550ml segar higienis.", "product_img": "https://images.unsplash.com/photo-1608885898957-a599fb18de37?q=80&w=200&auto=format&fit=crop" },
        "shopee": { "price": 2600, "rating": 4.8, "shop": "Sembako Online Murah", "desc": "VIT botol 550ml karton atau eceran termurah se-marketplace.", "product_img": "https://images.unsplash.com/photo-1608885898957-a599fb18de37?q=80&w=200&auto=format&fit=crop" }
    },
    "marlboro_filter_black": {
        "clean_name": "Rokok Marlboro Filter Black 16",
        "tokopedia": { "price": 41500, "rating": 4.9, "shop": "Agen Rokok Jaya", "desc": "Marlboro Filter Black isi 16 batang kretek rasa mantap Philip Morris.", "product_img": "https://images.unsplash.com/photo-1551028719-00167b16eac5?q=80&w=200&auto=format&fit=crop" },
        "shopee": { "price": 41100, "rating": 4.9, "shop": "Toko Sembako Utama", "desc": "Marlboro Filter Black 16 original cukai terbaru garansi segel resmi.", "product_img": "https://images.unsplash.com/photo-1551028719-00167b16eac5?q=80&w=200&auto=format&fit=crop" }
    },
    "background": { "clean_name": "Sistem Standby", "is_background": True }
}

def clean_product_label(label):
    if label in MARKETPLACE_DATABASE: return MARKETPLACE_DATABASE[label]["clean_name"]
    return label.replace("_", " ").title()

@app.route('/api/save-dataset', methods=['POST'])
def save_dataset():
    data = request.json
    product_name = data.get("product_name", "unknown").replace(" ", "_").lower()
    images = data.get("images", [])
    if not images: return jsonify({"status": "error", "message": "No images"}), 400
    product_folder = os.path.join(DATASET_BASE_DIR, product_name)
    if not os.path.exists(product_folder): os.makedirs(product_folder)
    for index, base64_str in enumerate(images):
        if "," in base64_str: base64_str = base64_str.split(",")[1]
        with open(os.path.join(product_folder, f"{product_name}_{index+1}.jpg"), "wb") as f: f.write(base64.b64decode(base64_str))
    return jsonify({"status": "success"}), 200

@app.route('/api/search-marketplace', methods=['POST'])
def search_marketplace():
    data = request.json
    ai_label = data.get("ai_label", "").lower().strip()
    if not ai_label or ai_label == "background": return jsonify({"status": "idle"}), 200
    product_info = MARKETPLACE_DATABASE.get(ai_label)
    encoded_query = urllib.parse.quote(clean_product_label(ai_label))
    tokopedia_search_url = f"https://www.tokopedia.com/search?st=product&q={encoded_query}"
    shopee_search_url = f"https://shopee.co.id/search?keyword={encoded_query}"
    
    if product_info and not product_info.get("is_background"):
        response_data = {
            "status": "success", "product_title": product_info["clean_name"],
            "tokopedia": { **product_info["tokopedia"], "product_url": tokopedia_search_url },
            "shopee": { **product_info["shopee"], "product_url": shopee_search_url }
        }
    else:
        clean_name = clean_product_label(ai_label)
        response_data = {
            "status": "success", "product_title": clean_name,
            "tokopedia": { "price": 25000, "rating": 4.7, "shop": "Retail Lokal", "desc": f"Cari {clean_name} otomatis.", "product_url": tokopedia_search_url, "product_img": "https://images.unsplash.com/photo-1531403009284-440f080d1e12?q=80&w=200" },
            "shopee": { "price": 24500, "rating": 4.6, "shop": "Grosir Online", "desc": f"Hasil komparasi instan {clean_name}.", "product_url": shopee_search_url, "product_img": "https://images.unsplash.com/photo-1531403009284-440f080d1e12?q=80&w=200" }
        }
    return jsonify(response_data), 200

if __name__ == '__main__':
    app.run(port=5000, debug=True)