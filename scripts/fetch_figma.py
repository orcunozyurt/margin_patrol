import yaml, requests, os, sys

FIGMA_TOKEN = os.environ.get("FIGMA_TOKEN")
if not FIGMA_TOKEN:
    sys.exit("Error: FIGMA_TOKEN environment variable is not set.")

with open("figma_map.yaml") as f:
    config = yaml.safe_load(f)

FILE_KEY = config["figma_file_key"]
os.makedirs("figma_renders", exist_ok=True)

for screen in config["screens"]:
    node_id  = screen["figma_node_id"]
    name     = screen["name"]
    safe_id  = node_id.replace(":", "-")
    out_path  = f"figma_renders/{name}.png"
    if os.path.exists(out_path):
        print(f"[CACHE] {name} already fetched  →  {out_path}")
        continue

    # Step 1: get the CDN URL for this frame at 2x
    headers = {"X-Figma-Token": FIGMA_TOKEN}
    api_url = (f"https://api.figma.com/v1/images/{FILE_KEY}"
               f"?ids={node_id}&format=png&scale=2")
               
    max_retries = 5
    for attempt in range(max_retries):
        r = requests.get(api_url, headers=headers)
        if r.status_code == 429:
            retry_after = int(r.headers.get("Retry-After", 2 ** attempt))
            print(f"[WARN] 429 Too Many Requests for {name}. Retrying in {retry_after}s...")
            import time
            time.sleep(retry_after)
            continue
        r.raise_for_status()
        break
        
    data = r.json()

    if data.get("err"):
        sys.exit(f"Figma API error for {name}: {data['err']}")

    image_url = data["images"].get(safe_id) or data["images"].get(node_id)
    if not image_url:
        sys.exit(f"No image returned for node {node_id} ({name})")

    # Step 2: download the PNG
    img_bytes = requests.get(image_url).content
    with open(out_path, "wb") as fh:
        fh.write(img_bytes)

    print(f"[OK] {name}  →  {out_path}")
