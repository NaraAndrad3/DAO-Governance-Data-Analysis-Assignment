import requests
import json
import time
from tqdm import tqdm


LIST_PROPOSALS_URL = "https://www.comp.xyz/latest.json"
PROPOSAL_CONTENT_URL = "https://www.comp.xyz/t/{proposal_id}.json"
PER_PAGE = 100
TOTAL_PROPOSALS_TO_FETCH = 200
OUTPUT_FILE = "compound_dao_data.json"
SLEEP_TIME = 1

all_proposals_data = []


print("Iniciando a coleta da lista de propostas...")
proposal_ids = []
page_num = 0

while True:
    page_num += 1

    url = f"{LIST_PROPOSALS_URL}?page={page_num}&per_page={PER_PAGE}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status() 
        data = response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro na requisição da página {page_num}: {e}")
        break

 
    topics = data.get('topic_list', {}).get('topics', [])

    if not topics:
        print("Fim das páginas ou nenhuma proposta encontrada.")
        break

    for topic in topics:
        proposal_ids.append(topic['id'])

    print(f"Página {page_num} coletada. Total de IDs: {len(proposal_ids)}")

    if TOTAL_PROPOSALS_TO_FETCH != 'all' and len(proposal_ids) >= TOTAL_PROPOSALS_TO_FETCH:
        proposal_ids = proposal_ids[:TOTAL_PROPOSALS_TO_FETCH]
        print(f"Limite de {TOTAL_PROPOSALS_TO_FETCH} propostas alcançado.")
        break
        
    time.sleep(SLEEP_TIME) 


print("\nIniciando a coleta de conteúdo e discussões...")


for proposal_id in tqdm(proposal_ids, desc="Coletando Propostas"):
    

    url = PROPOSAL_CONTENT_URL.format(proposal_id=proposal_id)
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        proposal_data = response.json()
        
       
        proposal_record = {
            'proposal_id': proposal_id,
            'title': proposal_data.get('title'),
            'main_post': None,
            'replies': [],
         
        }
        
       
        posts = proposal_data.get('post_stream', {}).get('posts', [])
        
        for post in posts:
           
            if post['post_number'] == 1:
                proposal_record['main_post'] = post.get('cooked') 
            else:
   
                proposal_record['replies'].append({
                    'post_number': post['post_number'],
                    'cooked_content': post.get('cooked'),
                    'username': post.get('username'),
                    'created_at': post.get('created_at')
                })
                
        all_proposals_data.append(proposal_record)
        
    except requests.exceptions.RequestException as e:
        print(f"\n[AVISO] Erro ao buscar conteúdo para ID {proposal_id}: {e}")

    time.sleep(SLEEP_TIME)

with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    json.dump(all_proposals_data, f, ensure_ascii=False, indent=4)

print(f"\nColeta concluída! {len(all_proposals_data)} propostas salvas em '{OUTPUT_FILE}'.")