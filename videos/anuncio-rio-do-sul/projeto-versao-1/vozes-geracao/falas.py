# Elenco e falas do anuncio. Vozes desenhadas por descricao (Qwen3-TTS VoiceDesign, Apache 2.0)
BR="Native Brazilian Portuguese speaker with a natural Brazilian accent (not European Portuguese). "
VOZ={
 'luz':   BR+"A charismatic young Brazilian man around 28 years old, bright warm voice with an audible smile, playful and confident, energetic TV commercial delivery, crisp and close to the microphone.",
 'design':BR+"A sassy confident Brazilian woman around 30 years old, stylish diva attitude, medium-high voice, theatrical and funny, crisp diction, cartoon character energy.",
 'texto': BR+"A suave Brazilian man around 45 years old with a deep velvety radio announcer voice, charming, slow and self-assured, slight smirk.",
 'fotos': BR+"A tiny excited cartoon character, very high-pitched cute childlike voice, bubbly, enthusiastic, speaks fast with joy.",
 'codigo':BR+"A nerdy hyperactive young Brazilian man around 20 years old, slightly high tenor voice, talks fast and witty, clever and excited, cartoon character energy.",
 'zap':   BR+"A cheerful friendly Brazilian woman around 25 years old, bright bubbly voice, chatty and warm, big smile, upbeat cartoon character energy.",
 'publicar':BR+"An epic dramatic Brazilian showman, powerful low-mid male voice, builds suspense and then shouts with triumphant joy like a TV show host.",
}
FALAS={
 '01_luz_ei':      ('luz',"Ei, Rio do Sul! Cadê o seu site?","Calls out to the viewer cheerfully, then asks teasingly."),
 '02_luz_equipe':  ('luz',"Relaxa. Eu trouxe a equipe!","Cool and reassuring, then proud and excited."),
 '03_bora':        (None ,"Bora construir!","Shouts with excitement, team spirit."),
 '04_design':      ('design',"Aqui, feio não entra!","Sassy and firm, snapping."),
 '05_texto':       ('texto',"Eu escrevo, você vende.","Charming and confident."),
 '06_fotos':       ('fotos',"Hummm... essa deu até fome!","Delighted, mouth-watering, giggling."),
 '07_codigo':      ('codigo',"Abre num piscar de olhos!","Fast and proud."),
 '08_zap':         ('zap',"Clicou, caiu no seu zap!","Cheerful and catchy, rhythmic."),
 '09_publicar':    ('publicar',"E... tá no ar!","Suspense, then triumphant shout."),
 '10_design_quanto':('design',"Tá, mas tudo isso por quanto?","Curious and suspicious."),
 '11_texto_300':   ('texto',"Trezentos reais.","Cool, calm, with a smirk."),
 '12_so':          (None,"Só?!","Shocked and amazed, shouting."),
 '13_luz_regiao':  ('luz',"Sites pra Rio do Sul e região, por apenas trezentos reais.","Clear, inviting commercial tone, emphasizes the price."),
 '14_luz_final':   ('luz',"Entra uma ideia, sai um site. Chama no WhatsApp!","Warm and memorable slogan, then an energetic call to action."),
}

# segunda rodada: diccao mais clara para as vozes agudas
VOZ['fotos']=BR+"A sweet cheerful young woman around 20 years old with a high-pitched cute voice, very clear diction, delighted and playful, cartoon character energy, close to the microphone."
VOZ['zap']=BR+"A cheerful friendly Brazilian woman around 28 years old, bright warm voice, very clear diction, big smile, upbeat commercial delivery, close to the microphone."
VOZ['publicar']=BR+"A Brazilian TV show host, powerful warm male voice around 40 years old, builds suspense and then celebrates with triumphant joy, very clear diction."
FALAS['06_fotos']=('fotos',"Hummm, essa deu até fome!","Savoring something delicious, then delighted.")
FALAS['08_zap']=('zap',"Clicou? Caiu no seu zap!","Cheerful and catchy, short question then happy answer.")
FALAS['09_publicar']=('publicar',"Eee... tá no ar!","Long suspense on the first vowel, then a triumphant announcement.")
FALAS['03_bora2']=(None,"Bora construir!","Shouts with excitement, team spirit.")

FALAS['14a_luz']=('luz',"Entra uma ideia, sai um site.",'')
FALAS['14b_luz']=('luz',"Chama no WhatsApp!",'')
# comemoracao em grupo
for _q,_x in (('design',"Uhul!"),('texto',"Aí sim!"),('fotos',"Eba!"),('codigo',"Uhul!"),('zap',"Eba!"),('publicar',"Aê!")): FALAS['15_eba_'+_q]=(_q,_x,"Cheers with explosive joy, short shout, celebrating with friends.")
