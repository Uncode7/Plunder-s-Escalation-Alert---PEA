from __future__ import annotations

LANGUAGE_OPTIONS = [
    ("pt-BR", "🇧🇷 Português (Brasil)"),
    ("en", "🇺🇸 English"),
    ("es", "🇪🇸 Español"),
    ("fr", "🇫🇷 Français"),
    ("de", "🇩🇪 Deutsch"),
    ("it", "🇮🇹 Italiano"),
    ("ru", "🇷🇺 Русский"),
    ("zh-CN", "🇨🇳 中文（简体）"),
]

EN = {
    "app_language": "App language:",
    "status_stopped": "STOPPED",
    "status_monitoring": "MONITORING",
    "tab_monitor": "Monitoring",
    "tab_regions": "Regions",
    "tab_filters": "Filters",
    "tab_history": "History",
    "start_windows": "Start with Windows",
    "minimize_tray": "Close to system tray",
    "monitor_start": "Start monitoring when the app opens",
    "ready": "Ready.",
    "source_group": "Chat source",
    "chatlogs_folder": "Chatlogs folder:",
    "detecting_chatlogs": "Detecting Documents\\EVE\\logs\\Chatlogs...",
    "choose_folder": "Choose folder",
    "refresh_channels": "Refresh channels",
    "channels_group": "Monitored channels and sounds",
    "channels_info": "Select one or more chats. Each selected chat can use a different sound.",
    "column_monitor": "Monitor",
    "column_channel": "Channel",
    "column_sound": "Sound",
    "column_custom": "Custom audio",
    "column_test": "Test",
    "choose_wav": "Choose .wav",
    "change_wav": "Change .wav",
    "test": "Test",
    "no_chatlogs": "No chatlogs found",
    "no_channels": "No channels detected",
    "chatlogs_not_found": "EVE Chatlogs folder not found.",
    "channels_detected": "{count} channel(s) detected.",
    "universe_group": "Universe database",
    "update_universe": "Update universe data",
    "universe_ready": "Local database ready: {regions} regions and {systems} systems. Updated on {updated}.",
    "universe_missing": "The universe database has not been downloaded yet. Click Update universe data once to enable the complete region list.",
    "rule_group": "Active rule",
    "start_monitoring": "Start monitoring",
    "stop": "Stop",
    "test_selected_sound": "Test selected sound",
    "regions_info": "Select every region where you accept escalation offers. Any system inside a selected region will be recognized automatically.",
    "search_region": "Search region:",
    "region_placeholder": "Example: Tenerifis, Catch, Insmother",
    "select_visible": "Select visible",
    "clear_visible": "Clear visible",
    "regions_selected": "{count} region(s) selected",
    "systems_group": "System adjustments",
    "extra_systems": "Extra systems, one per line:",
    "ignored_systems": "Ignored systems, one per line:",
    "extra_placeholder": "JQP-7K\nL4M-N2",
    "ignored_placeholder": "A system inside a selected region that you do not want",
    "keywords_group": "Required words",
    "one_per_line": "One per line:",
    "keyword_rule": "Rule:",
    "keyword_any": "Any of the words",
    "keyword_all": "All words",
    "keywords_hint": "The alert requires a monitored system and the word rule below.",
    "test_message_group": "Test a message",
    "test_rule": "Test rule",
    "save_filters": "Save filters",
    "history_time": "Time",
    "history_channel": "Channel",
    "history_system": "System",
    "history_region": "Region",
    "history_author": "Author",
    "history_message": "Message",
    "clear_history": "Clear history",
    "tray_open": "Open PEARL",
    "tray_start": "Start monitoring",
    "tray_stop": "Stop monitoring",
    "tray_quit": "Exit",
    "filters_saved": "Filters saved.",
    "autostart_title": "Automatic startup",
    "choose_chatlogs_title": "Choose Chatlogs folder",
    "universe_updated": "Universe data updated.",
    "universe_update_failed": "Could not update universe data:\n{error}",
    "universe_error_title": "Update error",
    "summary_channels": "Channels: <b>{channels}</b><br>",
    "summary_regions": "Regions: <b>{regions}</b> | Extra systems: <b>{extras}</b> | Ignored: <b>{ignored}</b><br>",
    "summary_keywords": "Required words: <b>{keywords}</b><br>",
    "summary_targets": "Systems currently covered by the rule: <b>{targets}</b>",
    "none": "none",
    "choose_sound_title": "Choose alert sound",
    "wav_filter": "WAV audio (*.wav)",
    "rule_found_title": "Rule matched",
    "rule_found_body": "System: {system}\nRegion: {region}\nWord: {keyword}",
    "not_required": "not required",
    "no_alert_title": "No alert",
    "invalid_channel_title": "Invalid channel",
    "invalid_channel_body": "Select at least one valid chat channel.",
    "no_system_title": "No systems configured",
    "no_system_body": "Select at least one region or add a system manually.",
    "monitoring_channels": "Monitoring {count} channel(s). New messages only.",
    "monitoring_stopped": "Monitoring stopped.",
    "alert_title": "Escalation in {system}",
    "alert_status": "ALERT [{channel}]: {system} in {region} - {message}",
    "tray_active_title": "PEARL is still active",
    "tray_active_body": "Monitoring continues in the Windows system tray.",
    "sound_default": "Classic alert",
    "sound_money": "Money chime",
    "sound_siren": "Siren",
    "sound_custom": "Custom .wav",
    "custom_not_selected": "No custom file",
    "monitor_selection_changed": "Monitored channel selection updated.",
    "reason_no_targets": "No region or system is configured",
    "reason_no_system": "No monitored system was found",
    "reason_missing_keyword": "A required word is missing",
    "manual_system": "Manual system",
    "progress_connecting": "Connecting to the official EVE server...",
    "progress_downloading": "Downloading official SDE... {mb:.1f} MB",
    "progress_read_regions": "Reading SDE regions...",
    "progress_link_systems": "Linking systems and regions...",
    "progress_saving": "Saving local database...",
    "progress_done": "Universe database updated.",
    "sde_missing_file": "{filename} was not found inside the SDE",
}

TRANSLATIONS = {
    "en": EN,
    "pt-BR": {
        "app_language": "Idioma do aplicativo:", "status_stopped": "PARADO", "status_monitoring": "MONITORANDO",
        "tab_monitor": "Monitoramento", "tab_regions": "Regiões", "tab_filters": "Filtros", "tab_history": "Histórico",
        "start_windows": "Abrir junto com o Windows", "minimize_tray": "Fechar para a bandeja", "monitor_start": "Iniciar monitoramento ao abrir",
        "ready": "Pronto.", "source_group": "Fonte do chat", "chatlogs_folder": "Pasta de chatlogs:",
        "detecting_chatlogs": "Detectando Documents\\EVE\\logs\\Chatlogs...", "choose_folder": "Escolher pasta", "refresh_channels": "Atualizar canais",
        "channels_group": "Canais monitorados e sons", "channels_info": "Marque um ou vários chats. Cada chat selecionado pode usar um som diferente.",
        "column_monitor": "Monitorar", "column_channel": "Canal", "column_sound": "Som", "column_custom": "Áudio personalizado", "column_test": "Teste",
        "choose_wav": "Escolher .wav", "change_wav": "Trocar .wav", "test": "Testar", "no_chatlogs": "Nenhum chatlog encontrado", "no_channels": "Nenhum canal detectado",
        "chatlogs_not_found": "Pasta de chatlogs do EVE não encontrada.", "channels_detected": "{count} canal(is) detectado(s).",
        "universe_group": "Banco do universo", "update_universe": "Atualizar dados do universo",
        "universe_ready": "Banco local pronto: {regions} regiões e {systems} sistemas. Atualizado em {updated}.",
        "universe_missing": "O banco do universo ainda não foi baixado. Clique em Atualizar dados do universo uma vez para habilitar a seleção completa de regiões.",
        "rule_group": "Regra ativa", "start_monitoring": "Iniciar monitoramento", "stop": "Parar", "test_selected_sound": "Testar som selecionado",
        "regions_info": "Marque todas as regiões onde você aceita comprar escalations. Qualquer sistema pertencente a uma região marcada será reconhecido automaticamente.",
        "search_region": "Pesquisar região:", "region_placeholder": "Ex.: Tenerifis, Catch, Insmother", "select_visible": "Marcar visíveis", "clear_visible": "Desmarcar visíveis",
        "regions_selected": "{count} região(ões) selecionada(s)", "systems_group": "Ajustes de sistemas", "extra_systems": "Sistemas extras, um por linha:",
        "ignored_systems": "Sistemas ignorados, um por linha:", "extra_placeholder": "JQP-7K\nL4M-N2", "ignored_placeholder": "Sistema dentro da região que você não quer",
        "keywords_group": "Palavras obrigatórias", "one_per_line": "Uma por linha:", "keyword_rule": "Regra:", "keyword_any": "Qualquer uma das palavras",
        "keyword_all": "Todas as palavras", "keywords_hint": "O alerta exige um sistema monitorado e a regra de palavras abaixo.",
        "test_message_group": "Testar uma mensagem", "test_rule": "Testar regra", "save_filters": "Salvar filtros",
        "history_time": "Horário", "history_channel": "Canal", "history_system": "Sistema", "history_region": "Região", "history_author": "Autor", "history_message": "Mensagem",
        "clear_history": "Limpar histórico", "tray_open": "Abrir PEARL", "tray_start": "Iniciar monitoramento", "tray_stop": "Parar monitoramento", "tray_quit": "Sair",
        "filters_saved": "Filtros salvos.", "autostart_title": "Inicialização automática", "choose_chatlogs_title": "Escolher pasta Chatlogs",
        "universe_updated": "Dados do universo atualizados.", "universe_update_failed": "Não foi possível atualizar os dados do universo:\n{error}", "universe_error_title": "Erro na atualização",
        "summary_channels": "Canais: <b>{channels}</b><br>", "summary_regions": "Regiões: <b>{regions}</b> | Sistemas extras: <b>{extras}</b> | Ignorados: <b>{ignored}</b><br>",
        "summary_keywords": "Palavras obrigatórias: <b>{keywords}</b><br>", "summary_targets": "Sistemas atualmente cobertos pela regra: <b>{targets}</b>", "none": "nenhum",
        "choose_sound_title": "Escolher som de alerta", "wav_filter": "Áudio WAV (*.wav)", "rule_found_title": "Regra encontrada",
        "rule_found_body": "Sistema: {system}\nRegião: {region}\nPalavra: {keyword}", "not_required": "não exigida", "no_alert_title": "Sem alerta",
        "invalid_channel_title": "Canal inválido", "invalid_channel_body": "Selecione pelo menos um canal de chat válido.",
        "no_system_title": "Nenhum sistema configurado", "no_system_body": "Selecione pelo menos uma região ou adicione um sistema manual.",
        "monitoring_channels": "Monitorando {count} canal(is). Apenas mensagens novas.", "monitoring_stopped": "Monitoramento parado.",
        "alert_title": "Escalation em {system}", "alert_status": "ALERTA [{channel}]: {system} em {region} - {message}",
        "tray_active_title": "PEARL continua ativo", "tray_active_body": "O monitoramento permanece na bandeja do Windows.",
        "sound_default": "Alerta clássico", "sound_money": "Som de dinheiro", "sound_siren": "Sirene", "sound_custom": ".wav personalizado",
        "custom_not_selected": "Nenhum arquivo personalizado", "monitor_selection_changed": "Seleção de canais monitorados atualizada.",
        "reason_no_targets": "Nenhuma região ou sistema configurado", "reason_no_system": "Nenhum sistema monitorado encontrado", "reason_missing_keyword": "Palavra obrigatória ausente",
        "manual_system": "Sistema manual", "progress_connecting": "Conectando ao servidor oficial do EVE...", "progress_downloading": "Baixando SDE oficial... {mb:.1f} MB",
        "progress_read_regions": "Lendo regiões do SDE...", "progress_link_systems": "Relacionando sistemas e regiões...", "progress_saving": "Salvando banco local...",
        "progress_done": "Banco do universo atualizado.", "sde_missing_file": "{filename} não foi encontrado dentro do SDE",
    },
    "es": {
        "app_language": "Idioma de la aplicación:", "status_stopped": "DETENIDO", "status_monitoring": "MONITOREANDO",
        "tab_monitor": "Monitoreo", "tab_regions": "Regiones", "tab_filters": "Filtros", "tab_history": "Historial",
        "start_windows": "Iniciar con Windows", "minimize_tray": "Cerrar a la bandeja", "monitor_start": "Iniciar monitoreo al abrir",
        "ready": "Listo.", "source_group": "Fuente del chat", "chatlogs_folder": "Carpeta de chatlogs:", "choose_folder": "Elegir carpeta", "refresh_channels": "Actualizar canales",
        "channels_group": "Canales monitoreados y sonidos", "channels_info": "Selecciona uno o varios chats. Cada chat puede usar un sonido diferente.",
        "column_monitor": "Monitorear", "column_channel": "Canal", "column_sound": "Sonido", "column_custom": "Audio personalizado", "column_test": "Prueba",
        "choose_wav": "Elegir .wav", "change_wav": "Cambiar .wav", "test": "Probar", "no_chatlogs": "No se encontraron chatlogs", "no_channels": "No se detectaron canales",
        "chatlogs_not_found": "No se encontró la carpeta Chatlogs de EVE.", "channels_detected": "{count} canal(es) detectado(s).",
        "universe_group": "Base de datos del universo", "update_universe": "Actualizar datos del universo",
        "universe_ready": "Base local lista: {regions} regiones y {systems} sistemas. Actualizada el {updated}.", "universe_missing": "La base del universo aún no se descargó. Pulsa Actualizar datos del universo una vez.",
        "rule_group": "Regla activa", "start_monitoring": "Iniciar monitoreo", "stop": "Detener", "test_selected_sound": "Probar sonido seleccionado",
        "regions_info": "Marca todas las regiones donde aceptas ofertas de escalations. Cualquier sistema de una región marcada será reconocido.",
        "search_region": "Buscar región:", "select_visible": "Marcar visibles", "clear_visible": "Desmarcar visibles", "regions_selected": "{count} región(es) seleccionada(s)",
        "systems_group": "Ajustes de sistemas", "extra_systems": "Sistemas extra, uno por línea:", "ignored_systems": "Sistemas ignorados, uno por línea:",
        "keywords_group": "Palabras obligatorias", "one_per_line": "Una por línea:", "keyword_rule": "Regla:", "keyword_any": "Cualquiera de las palabras", "keyword_all": "Todas las palabras",
        "keywords_hint": "La alerta requiere un sistema monitoreado y la regla de palabras indicada.", "test_message_group": "Probar un mensaje", "test_rule": "Probar regla", "save_filters": "Guardar filtros",
        "history_time": "Hora", "history_channel": "Canal", "history_system": "Sistema", "history_region": "Región", "history_author": "Autor", "history_message": "Mensaje", "clear_history": "Limpiar historial",
        "tray_open": "Abrir PEARL", "tray_start": "Iniciar monitoreo", "tray_stop": "Detener monitoreo", "tray_quit": "Salir", "filters_saved": "Filtros guardados.",
        "autostart_title": "Inicio automático", "choose_chatlogs_title": "Elegir carpeta Chatlogs", "universe_updated": "Datos del universo actualizados.",
        "universe_update_failed": "No se pudieron actualizar los datos del universo:\n{error}", "universe_error_title": "Error de actualización",
        "summary_channels": "Canales: <b>{channels}</b><br>", "summary_regions": "Regiones: <b>{regions}</b> | Sistemas extra: <b>{extras}</b> | Ignorados: <b>{ignored}</b><br>",
        "summary_keywords": "Palabras obligatorias: <b>{keywords}</b><br>", "summary_targets": "Sistemas cubiertos actualmente: <b>{targets}</b>", "none": "ninguno",
        "choose_sound_title": "Elegir sonido de alerta", "wav_filter": "Audio WAV (*.wav)", "rule_found_title": "Regla encontrada",
        "rule_found_body": "Sistema: {system}\nRegión: {region}\nPalabra: {keyword}", "not_required": "no requerida", "no_alert_title": "Sin alerta",
        "invalid_channel_title": "Canal inválido", "invalid_channel_body": "Selecciona al menos un canal válido.", "no_system_title": "No hay sistemas configurados", "no_system_body": "Selecciona una región o añade un sistema manual.",
        "monitoring_channels": "Monitoreando {count} canal(es). Solo mensajes nuevos.", "monitoring_stopped": "Monitoreo detenido.", "alert_title": "Escalation en {system}",
        "alert_status": "ALERTA [{channel}]: {system} en {region} - {message}", "tray_active_title": "PEARL sigue activo", "tray_active_body": "El monitoreo continúa en la bandeja de Windows.",
        "sound_default": "Alerta clásico", "sound_money": "Sonido de dinero", "sound_siren": "Sirena", "sound_custom": ".wav personalizado", "custom_not_selected": "Sin archivo personalizado",
        "monitor_selection_changed": "Selección de canales actualizada.", "reason_no_targets": "No hay región o sistema configurado", "reason_no_system": "No se encontró ningún sistema monitoreado",
        "reason_missing_keyword": "Falta una palabra obligatoria", "manual_system": "Sistema manual", "progress_connecting": "Conectando al servidor oficial de EVE...",
        "progress_downloading": "Descargando SDE oficial... {mb:.1f} MB", "progress_read_regions": "Leyendo regiones del SDE...", "progress_link_systems": "Relacionando sistemas y regiones...",
        "progress_saving": "Guardando base local...", "progress_done": "Base del universo actualizada.", "sde_missing_file": "No se encontró {filename} dentro del SDE",
    },
    "fr": {
        "app_language": "Langue de l'application :", "status_stopped": "ARRÊTÉ", "status_monitoring": "SURVEILLANCE",
        "tab_monitor": "Surveillance", "tab_regions": "Régions", "tab_filters": "Filtres", "tab_history": "Historique",
        "start_windows": "Démarrer avec Windows", "minimize_tray": "Fermer dans la zone de notification", "monitor_start": "Démarrer la surveillance à l'ouverture",
        "ready": "Prêt.", "source_group": "Source du chat", "chatlogs_folder": "Dossier Chatlogs :", "choose_folder": "Choisir le dossier", "refresh_channels": "Actualiser les canaux",
        "channels_group": "Canaux surveillés et sons", "channels_info": "Sélectionnez un ou plusieurs chats. Chaque chat peut utiliser un son différent.",
        "column_monitor": "Surveiller", "column_channel": "Canal", "column_sound": "Son", "column_custom": "Audio personnalisé", "column_test": "Test",
        "choose_wav": "Choisir .wav", "change_wav": "Changer .wav", "test": "Tester", "no_chatlogs": "Aucun chatlog trouvé", "no_channels": "Aucun canal détecté",
        "chatlogs_not_found": "Dossier Chatlogs d'EVE introuvable.", "channels_detected": "{count} canal(aux) détecté(s).", "universe_group": "Base de données de l'univers",
        "update_universe": "Mettre à jour les données", "universe_ready": "Base locale prête : {regions} régions et {systems} systèmes. Mise à jour le {updated}.",
        "universe_missing": "La base de l'univers n'a pas encore été téléchargée. Cliquez une fois sur Mettre à jour les données.", "rule_group": "Règle active",
        "start_monitoring": "Démarrer la surveillance", "stop": "Arrêter", "test_selected_sound": "Tester le son sélectionné",
        "regions_info": "Cochez les régions où vous acceptez les offres d'escalation. Tout système d'une région cochée sera reconnu.", "search_region": "Rechercher une région :",
        "select_visible": "Cocher visibles", "clear_visible": "Décocher visibles", "regions_selected": "{count} région(s) sélectionnée(s)", "systems_group": "Ajustements des systèmes",
        "extra_systems": "Systèmes supplémentaires, un par ligne :", "ignored_systems": "Systèmes ignorés, un par ligne :", "keywords_group": "Mots obligatoires",
        "one_per_line": "Un par ligne :", "keyword_rule": "Règle :", "keyword_any": "N'importe lequel", "keyword_all": "Tous les mots",
        "keywords_hint": "L'alerte exige un système surveillé et la règle de mots ci-dessous.", "test_message_group": "Tester un message", "test_rule": "Tester la règle", "save_filters": "Enregistrer les filtres",
        "history_time": "Heure", "history_channel": "Canal", "history_system": "Système", "history_region": "Région", "history_author": "Auteur", "history_message": "Message", "clear_history": "Effacer l'historique",
        "tray_open": "Ouvrir PEARL", "tray_start": "Démarrer la surveillance", "tray_stop": "Arrêter la surveillance", "tray_quit": "Quitter", "filters_saved": "Filtres enregistrés.",
        "autostart_title": "Démarrage automatique", "choose_chatlogs_title": "Choisir le dossier Chatlogs", "universe_updated": "Données de l'univers mises à jour.",
        "universe_update_failed": "Impossible de mettre à jour les données :\n{error}", "universe_error_title": "Erreur de mise à jour",
        "summary_channels": "Canaux : <b>{channels}</b><br>", "summary_regions": "Régions : <b>{regions}</b> | Systèmes extra : <b>{extras}</b> | Ignorés : <b>{ignored}</b><br>",
        "summary_keywords": "Mots obligatoires : <b>{keywords}</b><br>", "summary_targets": "Systèmes actuellement couverts : <b>{targets}</b>", "none": "aucun",
        "choose_sound_title": "Choisir le son d'alerte", "wav_filter": "Audio WAV (*.wav)", "rule_found_title": "Règle trouvée",
        "rule_found_body": "Système : {system}\nRégion : {region}\nMot : {keyword}", "not_required": "non requis", "no_alert_title": "Aucune alerte",
        "invalid_channel_title": "Canal invalide", "invalid_channel_body": "Sélectionnez au moins un canal valide.", "no_system_title": "Aucun système configuré", "no_system_body": "Sélectionnez une région ou ajoutez un système manuellement.",
        "monitoring_channels": "Surveillance de {count} canal(aux). Nouveaux messages uniquement.", "monitoring_stopped": "Surveillance arrêtée.", "alert_title": "Escalation dans {system}",
        "alert_status": "ALERTE [{channel}] : {system} dans {region} - {message}", "tray_active_title": "PEARL reste actif", "tray_active_body": "La surveillance continue dans la zone de notification Windows.",
        "sound_default": "Alerte classique", "sound_money": "Son d'argent", "sound_siren": "Sirène", "sound_custom": ".wav personnalisé", "custom_not_selected": "Aucun fichier personnalisé",
        "monitor_selection_changed": "Sélection des canaux mise à jour.", "reason_no_targets": "Aucune région ou système configuré", "reason_no_system": "Aucun système surveillé trouvé",
        "reason_missing_keyword": "Un mot obligatoire manque", "manual_system": "Système manuel", "progress_connecting": "Connexion au serveur officiel EVE...",
        "progress_downloading": "Téléchargement du SDE officiel... {mb:.1f} MB", "progress_read_regions": "Lecture des régions du SDE...", "progress_link_systems": "Association des systèmes et régions...",
        "progress_saving": "Enregistrement de la base locale...", "progress_done": "Base de l'univers mise à jour.", "sde_missing_file": "{filename} est introuvable dans le SDE",
    },
    "de": {
        "app_language": "App-Sprache:", "status_stopped": "GESTOPPT", "status_monitoring": "ÜBERWACHUNG", "tab_monitor": "Überwachung", "tab_regions": "Regionen", "tab_filters": "Filter", "tab_history": "Verlauf",
        "start_windows": "Mit Windows starten", "minimize_tray": "In den Infobereich schließen", "monitor_start": "Überwachung beim Start aktivieren", "ready": "Bereit.",
        "source_group": "Chatquelle", "chatlogs_folder": "Chatlogs-Ordner:", "choose_folder": "Ordner wählen", "refresh_channels": "Kanäle aktualisieren",
        "channels_group": "Überwachte Kanäle und Töne", "channels_info": "Wähle einen oder mehrere Chats. Jeder Chat kann einen anderen Ton verwenden.",
        "column_monitor": "Überwachen", "column_channel": "Kanal", "column_sound": "Ton", "column_custom": "Eigene Audiodatei", "column_test": "Test",
        "choose_wav": ".wav wählen", "change_wav": ".wav ändern", "test": "Testen", "no_chatlogs": "Keine Chatlogs gefunden", "no_channels": "Keine Kanäle erkannt",
        "chatlogs_not_found": "EVE-Chatlogs-Ordner nicht gefunden.", "channels_detected": "{count} Kanal/Kanäle erkannt.", "universe_group": "Universumsdatenbank", "update_universe": "Universumsdaten aktualisieren",
        "universe_ready": "Lokale Datenbank bereit: {regions} Regionen und {systems} Systeme. Aktualisiert am {updated}.", "universe_missing": "Die Universumsdatenbank wurde noch nicht heruntergeladen. Klicke einmal auf Universumsdaten aktualisieren.",
        "rule_group": "Aktive Regel", "start_monitoring": "Überwachung starten", "stop": "Stoppen", "test_selected_sound": "Ausgewählten Ton testen",
        "regions_info": "Markiere alle Regionen, in denen du Escalation-Angebote annimmst. Systeme in markierten Regionen werden automatisch erkannt.", "search_region": "Region suchen:",
        "select_visible": "Sichtbare markieren", "clear_visible": "Sichtbare abwählen", "regions_selected": "{count} Region(en) ausgewählt", "systems_group": "Systemanpassungen",
        "extra_systems": "Zusätzliche Systeme, eines pro Zeile:", "ignored_systems": "Ignorierte Systeme, eines pro Zeile:", "keywords_group": "Erforderliche Wörter", "one_per_line": "Eines pro Zeile:",
        "keyword_rule": "Regel:", "keyword_any": "Eines der Wörter", "keyword_all": "Alle Wörter", "keywords_hint": "Der Alarm benötigt ein überwachtes System und die folgende Wortregel.",
        "test_message_group": "Nachricht testen", "test_rule": "Regel testen", "save_filters": "Filter speichern", "history_time": "Zeit", "history_channel": "Kanal", "history_system": "System",
        "history_region": "Region", "history_author": "Autor", "history_message": "Nachricht", "clear_history": "Verlauf löschen", "tray_open": "PEARL öffnen", "tray_start": "Überwachung starten",
        "tray_stop": "Überwachung stoppen", "tray_quit": "Beenden", "filters_saved": "Filter gespeichert.", "autostart_title": "Automatischer Start", "choose_chatlogs_title": "Chatlogs-Ordner wählen",
        "universe_updated": "Universumsdaten aktualisiert.", "universe_update_failed": "Universumsdaten konnten nicht aktualisiert werden:\n{error}", "universe_error_title": "Aktualisierungsfehler",
        "summary_channels": "Kanäle: <b>{channels}</b><br>", "summary_regions": "Regionen: <b>{regions}</b> | Extra-Systeme: <b>{extras}</b> | Ignoriert: <b>{ignored}</b><br>",
        "summary_keywords": "Erforderliche Wörter: <b>{keywords}</b><br>", "summary_targets": "Aktuell abgedeckte Systeme: <b>{targets}</b>", "none": "keine",
        "choose_sound_title": "Alarmton wählen", "wav_filter": "WAV-Audio (*.wav)", "rule_found_title": "Regel gefunden", "rule_found_body": "System: {system}\nRegion: {region}\nWort: {keyword}",
        "not_required": "nicht erforderlich", "no_alert_title": "Kein Alarm", "invalid_channel_title": "Ungültiger Kanal", "invalid_channel_body": "Wähle mindestens einen gültigen Chatkanal.",
        "no_system_title": "Keine Systeme konfiguriert", "no_system_body": "Wähle eine Region oder füge ein System manuell hinzu.", "monitoring_channels": "Überwachung von {count} Kanal/Kanälen. Nur neue Nachrichten.",
        "monitoring_stopped": "Überwachung gestoppt.", "alert_title": "Escalation in {system}", "alert_status": "ALARM [{channel}]: {system} in {region} - {message}",
        "tray_active_title": "PEARL bleibt aktiv", "tray_active_body": "Die Überwachung läuft im Windows-Infobereich weiter.", "sound_default": "Klassischer Alarm", "sound_money": "Geldklang",
        "sound_siren": "Sirene", "sound_custom": "Eigene .wav", "custom_not_selected": "Keine eigene Datei", "monitor_selection_changed": "Kanalauswahl aktualisiert.",
        "reason_no_targets": "Keine Region oder kein System konfiguriert", "reason_no_system": "Kein überwachtes System gefunden", "reason_missing_keyword": "Ein erforderliches Wort fehlt",
        "manual_system": "Manuelles System", "progress_connecting": "Verbindung zum offiziellen EVE-Server...", "progress_downloading": "Offizielles SDE wird heruntergeladen... {mb:.1f} MB",
        "progress_read_regions": "SDE-Regionen werden gelesen...", "progress_link_systems": "Systeme und Regionen werden verknüpft...", "progress_saving": "Lokale Datenbank wird gespeichert...",
        "progress_done": "Universumsdatenbank aktualisiert.", "sde_missing_file": "{filename} wurde im SDE nicht gefunden",
    },
    "it": {
        "app_language": "Lingua dell'app:", "status_stopped": "FERMO", "status_monitoring": "MONITORAGGIO", "tab_monitor": "Monitoraggio", "tab_regions": "Regioni", "tab_filters": "Filtri", "tab_history": "Cronologia",
        "start_windows": "Avvia con Windows", "minimize_tray": "Chiudi nell'area di notifica", "monitor_start": "Avvia monitoraggio all'apertura", "ready": "Pronto.",
        "source_group": "Fonte chat", "chatlogs_folder": "Cartella Chatlogs:", "choose_folder": "Scegli cartella", "refresh_channels": "Aggiorna canali",
        "channels_group": "Canali monitorati e suoni", "channels_info": "Seleziona una o più chat. Ogni chat può usare un suono diverso.", "column_monitor": "Monitora", "column_channel": "Canale",
        "column_sound": "Suono", "column_custom": "Audio personalizzato", "column_test": "Test", "choose_wav": "Scegli .wav", "change_wav": "Cambia .wav", "test": "Prova",
        "no_chatlogs": "Nessun chatlog trovato", "no_channels": "Nessun canale rilevato", "chatlogs_not_found": "Cartella Chatlogs di EVE non trovata.", "channels_detected": "{count} canale/i rilevato/i.",
        "universe_group": "Database dell'universo", "update_universe": "Aggiorna dati dell'universo", "universe_ready": "Database locale pronto: {regions} regioni e {systems} sistemi. Aggiornato il {updated}.",
        "universe_missing": "Il database dell'universo non è ancora stato scaricato. Premi una volta Aggiorna dati dell'universo.", "rule_group": "Regola attiva", "start_monitoring": "Avvia monitoraggio",
        "stop": "Ferma", "test_selected_sound": "Prova suono selezionato", "regions_info": "Seleziona le regioni in cui accetti offerte di escalation. Ogni sistema in una regione selezionata verrà riconosciuto.",
        "search_region": "Cerca regione:", "select_visible": "Seleziona visibili", "clear_visible": "Deseleziona visibili", "regions_selected": "{count} regione/i selezionata/e",
        "systems_group": "Regolazioni sistemi", "extra_systems": "Sistemi extra, uno per riga:", "ignored_systems": "Sistemi ignorati, uno per riga:", "keywords_group": "Parole obbligatorie",
        "one_per_line": "Una per riga:", "keyword_rule": "Regola:", "keyword_any": "Una qualsiasi", "keyword_all": "Tutte le parole", "keywords_hint": "L'avviso richiede un sistema monitorato e la regola di parole seguente.",
        "test_message_group": "Prova un messaggio", "test_rule": "Prova regola", "save_filters": "Salva filtri", "history_time": "Ora", "history_channel": "Canale", "history_system": "Sistema",
        "history_region": "Regione", "history_author": "Autore", "history_message": "Messaggio", "clear_history": "Cancella cronologia", "tray_open": "Apri PEARL", "tray_start": "Avvia monitoraggio",
        "tray_stop": "Ferma monitoraggio", "tray_quit": "Esci", "filters_saved": "Filtri salvati.", "autostart_title": "Avvio automatico", "choose_chatlogs_title": "Scegli cartella Chatlogs",
        "universe_updated": "Dati dell'universo aggiornati.", "universe_update_failed": "Impossibile aggiornare i dati:\n{error}", "universe_error_title": "Errore di aggiornamento",
        "summary_channels": "Canali: <b>{channels}</b><br>", "summary_regions": "Regioni: <b>{regions}</b> | Sistemi extra: <b>{extras}</b> | Ignorati: <b>{ignored}</b><br>",
        "summary_keywords": "Parole obbligatorie: <b>{keywords}</b><br>", "summary_targets": "Sistemi attualmente coperti: <b>{targets}</b>", "none": "nessuno",
        "choose_sound_title": "Scegli suono di avviso", "wav_filter": "Audio WAV (*.wav)", "rule_found_title": "Regola trovata", "rule_found_body": "Sistema: {system}\nRegione: {region}\nParola: {keyword}",
        "not_required": "non richiesta", "no_alert_title": "Nessun avviso", "invalid_channel_title": "Canale non valido", "invalid_channel_body": "Seleziona almeno un canale valido.",
        "no_system_title": "Nessun sistema configurato", "no_system_body": "Seleziona una regione o aggiungi un sistema manualmente.", "monitoring_channels": "Monitoraggio di {count} canale/i. Solo nuovi messaggi.",
        "monitoring_stopped": "Monitoraggio fermato.", "alert_title": "Escalation in {system}", "alert_status": "AVVISO [{channel}]: {system} in {region} - {message}",
        "tray_active_title": "PEARL resta attivo", "tray_active_body": "Il monitoraggio continua nell'area di notifica di Windows.", "sound_default": "Avviso classico", "sound_money": "Suono denaro",
        "sound_siren": "Sirena", "sound_custom": ".wav personalizzato", "custom_not_selected": "Nessun file personalizzato", "monitor_selection_changed": "Selezione canali aggiornata.",
        "reason_no_targets": "Nessuna regione o sistema configurato", "reason_no_system": "Nessun sistema monitorato trovato", "reason_missing_keyword": "Manca una parola obbligatoria",
        "manual_system": "Sistema manuale", "progress_connecting": "Connessione al server ufficiale EVE...", "progress_downloading": "Download SDE ufficiale... {mb:.1f} MB",
        "progress_read_regions": "Lettura regioni SDE...", "progress_link_systems": "Collegamento sistemi e regioni...", "progress_saving": "Salvataggio database locale...",
        "progress_done": "Database dell'universo aggiornato.", "sde_missing_file": "{filename} non è stato trovato nel SDE",
    },
    "ru": {
        "app_language": "Язык приложения:", "status_stopped": "ОСТАНОВЛЕНО", "status_monitoring": "МОНИТОРИНГ", "tab_monitor": "Мониторинг", "tab_regions": "Регионы", "tab_filters": "Фильтры", "tab_history": "История",
        "start_windows": "Запускать с Windows", "minimize_tray": "Закрывать в трей", "monitor_start": "Запускать мониторинг при открытии", "ready": "Готово.",
        "source_group": "Источник чата", "chatlogs_folder": "Папка Chatlogs:", "choose_folder": "Выбрать папку", "refresh_channels": "Обновить каналы",
        "channels_group": "Отслеживаемые каналы и звуки", "channels_info": "Выберите один или несколько чатов. Для каждого можно назначить отдельный звук.",
        "column_monitor": "Отслеживать", "column_channel": "Канал", "column_sound": "Звук", "column_custom": "Свой аудиофайл", "column_test": "Тест",
        "choose_wav": "Выбрать .wav", "change_wav": "Сменить .wav", "test": "Проверить", "no_chatlogs": "Chatlogs не найдены", "no_channels": "Каналы не найдены",
        "chatlogs_not_found": "Папка Chatlogs EVE не найдена.", "channels_detected": "Обнаружено каналов: {count}.", "universe_group": "База вселенной", "update_universe": "Обновить данные вселенной",
        "universe_ready": "Локальная база готова: регионов {regions}, систем {systems}. Обновлено: {updated}.", "universe_missing": "База вселенной ещё не загружена. Один раз нажмите Обновить данные вселенной.",
        "rule_group": "Активное правило", "start_monitoring": "Начать мониторинг", "stop": "Остановить", "test_selected_sound": "Проверить выбранный звук",
        "regions_info": "Отметьте регионы, где вы принимаете предложения escalation. Системы внутри отмеченных регионов распознаются автоматически.", "search_region": "Поиск региона:",
        "select_visible": "Отметить видимые", "clear_visible": "Снять видимые", "regions_selected": "Выбрано регионов: {count}", "systems_group": "Настройки систем",
        "extra_systems": "Дополнительные системы, по одной в строке:", "ignored_systems": "Игнорируемые системы, по одной в строке:", "keywords_group": "Обязательные слова",
        "one_per_line": "По одному в строке:", "keyword_rule": "Правило:", "keyword_any": "Любое из слов", "keyword_all": "Все слова", "keywords_hint": "Для сигнала нужны отслеживаемая система и указанное правило слов.",
        "test_message_group": "Проверить сообщение", "test_rule": "Проверить правило", "save_filters": "Сохранить фильтры", "history_time": "Время", "history_channel": "Канал",
        "history_system": "Система", "history_region": "Регион", "history_author": "Автор", "history_message": "Сообщение", "clear_history": "Очистить историю", "tray_open": "Открыть PEARL",
        "tray_start": "Начать мониторинг", "tray_stop": "Остановить мониторинг", "tray_quit": "Выход", "filters_saved": "Фильтры сохранены.", "autostart_title": "Автозапуск",
        "choose_chatlogs_title": "Выбрать папку Chatlogs", "universe_updated": "Данные вселенной обновлены.", "universe_update_failed": "Не удалось обновить данные:\n{error}", "universe_error_title": "Ошибка обновления",
        "summary_channels": "Каналы: <b>{channels}</b><br>", "summary_regions": "Регионы: <b>{regions}</b> | Доп. системы: <b>{extras}</b> | Игнорируются: <b>{ignored}</b><br>",
        "summary_keywords": "Обязательные слова: <b>{keywords}</b><br>", "summary_targets": "Систем под текущим правилом: <b>{targets}</b>", "none": "нет",
        "choose_sound_title": "Выбрать звук сигнала", "wav_filter": "Аудио WAV (*.wav)", "rule_found_title": "Правило найдено", "rule_found_body": "Система: {system}\nРегион: {region}\nСлово: {keyword}",
        "not_required": "не требуется", "no_alert_title": "Без сигнала", "invalid_channel_title": "Неверный канал", "invalid_channel_body": "Выберите хотя бы один действующий канал.",
        "no_system_title": "Системы не настроены", "no_system_body": "Выберите регион или добавьте систему вручную.", "monitoring_channels": "Отслеживается каналов: {count}. Только новые сообщения.",
        "monitoring_stopped": "Мониторинг остановлен.", "alert_title": "Escalation в {system}", "alert_status": "СИГНАЛ [{channel}]: {system}, регион {region} - {message}",
        "tray_active_title": "PEARL продолжает работу", "tray_active_body": "Мониторинг продолжается в системном трее Windows.", "sound_default": "Классический сигнал", "sound_money": "Звук денег",
        "sound_siren": "Сирена", "sound_custom": "Свой .wav", "custom_not_selected": "Свой файл не выбран", "monitor_selection_changed": "Выбор каналов обновлён.",
        "reason_no_targets": "Не настроен ни регион, ни система", "reason_no_system": "Отслеживаемая система не найдена", "reason_missing_keyword": "Отсутствует обязательное слово",
        "manual_system": "Ручная система", "progress_connecting": "Подключение к официальному серверу EVE...", "progress_downloading": "Загрузка официального SDE... {mb:.1f} MB",
        "progress_read_regions": "Чтение регионов SDE...", "progress_link_systems": "Связывание систем и регионов...", "progress_saving": "Сохранение локальной базы...",
        "progress_done": "База вселенной обновлена.", "sde_missing_file": "{filename} не найден внутри SDE",
    },
    "zh-CN": {
        "app_language": "应用语言：", "status_stopped": "已停止", "status_monitoring": "监控中", "tab_monitor": "监控", "tab_regions": "区域", "tab_filters": "筛选", "tab_history": "历史",
        "start_windows": "随 Windows 启动", "minimize_tray": "关闭到系统托盘", "monitor_start": "打开应用时开始监控", "ready": "就绪。",
        "source_group": "聊天来源", "chatlogs_folder": "聊天日志文件夹：", "choose_folder": "选择文件夹", "refresh_channels": "刷新频道",
        "channels_group": "监控频道和声音", "channels_info": "可选择一个或多个聊天频道，每个频道可设置不同提示音。", "column_monitor": "监控", "column_channel": "频道",
        "column_sound": "声音", "column_custom": "自定义音频", "column_test": "测试", "choose_wav": "选择 .wav", "change_wav": "更换 .wav", "test": "测试",
        "no_chatlogs": "未找到聊天日志", "no_channels": "未检测到频道", "chatlogs_not_found": "未找到 EVE Chatlogs 文件夹。", "channels_detected": "检测到 {count} 个频道。",
        "universe_group": "宇宙数据库", "update_universe": "更新宇宙数据", "universe_ready": "本地数据库已就绪：{regions} 个区域，{systems} 个星系。更新时间：{updated}。",
        "universe_missing": "尚未下载宇宙数据库。请点击一次“更新宇宙数据”以启用完整区域列表。", "rule_group": "当前规则", "start_monitoring": "开始监控", "stop": "停止",
        "test_selected_sound": "测试所选声音", "regions_info": "选择你愿意购买 escalation 的区域。所选区域内的任何星系都会被自动识别。", "search_region": "搜索区域：",
        "select_visible": "选择可见项", "clear_visible": "取消可见项", "regions_selected": "已选择 {count} 个区域", "systems_group": "星系调整",
        "extra_systems": "额外星系，每行一个：", "ignored_systems": "忽略星系，每行一个：", "keywords_group": "必需词语", "one_per_line": "每行一个：",
        "keyword_rule": "规则：", "keyword_any": "任意一个词", "keyword_all": "全部词语", "keywords_hint": "提示需要匹配监控星系和下方词语规则。",
        "test_message_group": "测试消息", "test_rule": "测试规则", "save_filters": "保存筛选", "history_time": "时间", "history_channel": "频道", "history_system": "星系",
        "history_region": "区域", "history_author": "作者", "history_message": "消息", "clear_history": "清空历史", "tray_open": "打开 PEARL", "tray_start": "开始监控",
        "tray_stop": "停止监控", "tray_quit": "退出", "filters_saved": "筛选已保存。", "autostart_title": "自动启动", "choose_chatlogs_title": "选择 Chatlogs 文件夹",
        "universe_updated": "宇宙数据已更新。", "universe_update_failed": "无法更新宇宙数据：\n{error}", "universe_error_title": "更新错误",
        "summary_channels": "频道：<b>{channels}</b><br>", "summary_regions": "区域：<b>{regions}</b> | 额外星系：<b>{extras}</b> | 忽略：<b>{ignored}</b><br>",
        "summary_keywords": "必需词语：<b>{keywords}</b><br>", "summary_targets": "当前规则覆盖的星系：<b>{targets}</b>", "none": "无",
        "choose_sound_title": "选择提示音", "wav_filter": "WAV 音频 (*.wav)", "rule_found_title": "规则匹配", "rule_found_body": "星系：{system}\n区域：{region}\n词语：{keyword}",
        "not_required": "不要求", "no_alert_title": "没有提示", "invalid_channel_title": "无效频道", "invalid_channel_body": "请至少选择一个有效聊天频道。",
        "no_system_title": "未配置星系", "no_system_body": "请选择至少一个区域或手动添加星系。", "monitoring_channels": "正在监控 {count} 个频道，仅处理新消息。",
        "monitoring_stopped": "监控已停止。", "alert_title": "{system} 的 Escalation", "alert_status": "提示 [{channel}]：{system}，{region} - {message}",
        "tray_active_title": "PEARL 仍在运行", "tray_active_body": "监控会继续在 Windows 系统托盘中运行。", "sound_default": "经典提示音", "sound_money": "金币提示音",
        "sound_siren": "警报声", "sound_custom": "自定义 .wav", "custom_not_selected": "未选择自定义文件", "monitor_selection_changed": "监控频道选择已更新。",
        "reason_no_targets": "未配置区域或星系", "reason_no_system": "未找到受监控的星系", "reason_missing_keyword": "缺少必需词语", "manual_system": "手动星系",
        "progress_connecting": "正在连接 EVE 官方服务器...", "progress_downloading": "正在下载官方 SDE... {mb:.1f} MB", "progress_read_regions": "正在读取 SDE 区域...",
        "progress_link_systems": "正在关联星系和区域...", "progress_saving": "正在保存本地数据库...", "progress_done": "宇宙数据库已更新。", "sde_missing_file": "SDE 中未找到 {filename}",
    },
}


_PLACEHOLDER_OVERRIDES = {
    "es": {
        "detecting_chatlogs": "Detectando Documents\\EVE\\logs\\Chatlogs...",
        "region_placeholder": "Ej.: Tenerifis, Catch, Insmother",
        "extra_placeholder": "JQP-7K\nL4M-N2",
        "ignored_placeholder": "Un sistema de la región que no deseas",
    },
    "fr": {
        "detecting_chatlogs": "Détection de Documents\\EVE\\logs\\Chatlogs...",
        "region_placeholder": "Ex. : Tenerifis, Catch, Insmother",
        "extra_placeholder": "JQP-7K\nL4M-N2",
        "ignored_placeholder": "Un système de la région que vous ne souhaitez pas",
    },
    "de": {
        "detecting_chatlogs": "Documents\\EVE\\logs\\Chatlogs wird gesucht...",
        "region_placeholder": "Beispiel: Tenerifis, Catch, Insmother",
        "extra_placeholder": "JQP-7K\nL4M-N2",
        "ignored_placeholder": "Ein System in der Region, das du nicht möchtest",
    },
    "it": {
        "detecting_chatlogs": "Rilevamento di Documents\\EVE\\logs\\Chatlogs...",
        "region_placeholder": "Es.: Tenerifis, Catch, Insmother",
        "extra_placeholder": "JQP-7K\nL4M-N2",
        "ignored_placeholder": "Un sistema della regione che non desideri",
    },
    "ru": {
        "detecting_chatlogs": "Поиск Documents\\EVE\\logs\\Chatlogs...",
        "region_placeholder": "Например: Tenerifis, Catch, Insmother",
        "extra_placeholder": "JQP-7K\nL4M-N2",
        "ignored_placeholder": "Система региона, которую нужно игнорировать",
    },
    "zh-CN": {
        "detecting_chatlogs": "正在检测 Documents\\EVE\\logs\\Chatlogs...",
        "region_placeholder": "例如：Tenerifis、Catch、Insmother",
        "extra_placeholder": "JQP-7K\nL4M-N2",
        "ignored_placeholder": "所选区域中你不想要的星系",
    },
}
for _language, _values in _PLACEHOLDER_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)



_ADDITIONAL_TRANSLATIONS = {
    "en": {
        "help_button": "Help?",
        "advanced_show": "Advanced data options",
        "advanced_hide": "Hide advanced data options",
        "universe_info": "The universe database is already included with the app. Most users do not need to update it manually. Use the button below only when you want to refresh the local map data from the official EVE source.",
        "choose_audio": "Choose audio",
        "change_audio": "Change audio",
        "audio_filter": "Audio files (*.wav *.mp3);;WAV audio (*.wav);;MP3 audio (*.mp3)",
        "exact_system_match": "Only exact system name",
        "prefix_match_hint": "If exact matching is disabled, the app also accepts unique prefixes with 3 or more characters, such as \"JQP\" for \"JQP-7K\". Exact matching is safer and is enabled by default.",
        "summary_match_mode": "System matching: <b>{mode}</b><br>",
        "match_mode_exact": "exact name",
        "match_mode_prefix": "prefix of 3+ characters",
        "reason_prefix_ambiguous": "The system prefix is ambiguous",
        "monitor_failed": "Monitoring stopped because of an internal error:\n{error}",
        "monitor_restarting": "Restarting monitoring with the updated channel selection...",
        "help_monitor_title": "Monitoring help",
        "help_monitor_body": "1. PEARL automatically tries to find the EVE Chatlogs folder.\n2. Mark one or more chat channels to monitor.\n3. Choose a sound for each channel, classic, money, siren, or your own .wav/.mp3.\n4. Click Start monitoring.\n5. Only messages written after monitoring starts can trigger alerts.\n\nTip: the advanced data section is optional. In normal use, the included universe database is already enough.",
        "help_regions_title": "Regions help",
        "help_regions_body": "Select every region where you want to buy escalations. Any solar system that belongs to a selected region becomes valid automatically.\n\nYou can search for a region name, mark visible results, and clear visible results.\n\nIf you prefer, you can leave regions empty and use the Filters tab to add specific systems manually.",
        "help_filters_title": "Filters help",
        "help_filters_body": "Extra systems: systems accepted even if their region is not selected.\nIgnored systems: systems that should never alert, even if their region is selected.\nRequired words: usually keep entries like 10/10 and 10-10.\n\nExact system name: safest mode.\nIf disabled, PEARL can also recognize unique prefixes with 3 or more characters, for example \"JQP\" for \"JQP-7K\".\n\nExample message: selling guristas 10-10 JQP 150m",
        "help_history_title": "History help",
        "help_history_body": "The History tab records each alert that matched your rules.\n\nColumns show time, channel, system, region, author, and the full message.\n\nUse it to confirm which alerts were found and in which channel they appeared.",
    },
    "pt-BR": {
        "help_button": "Ajuda?",
        "advanced_show": "Opções avançadas de dados",
        "advanced_hide": "Ocultar opções avançadas de dados",
        "universe_info": "O banco do universo já vem incluído no aplicativo. A maioria das pessoas não precisa atualizar isso manualmente. Use o botão abaixo apenas se quiser renovar os dados locais do mapa a partir da fonte oficial do EVE.",
        "choose_audio": "Escolher áudio",
        "change_audio": "Trocar áudio",
        "audio_filter": "Arquivos de áudio (*.wav *.mp3);;Áudio WAV (*.wav);;Áudio MP3 (*.mp3)",
        "exact_system_match": "Somente nome exato do sistema",
        "prefix_match_hint": "Se a correspondência exata for desativada, o app também aceita prefixos únicos com 3 ou mais caracteres, como \"JQP\" para \"JQP-7K\". A correspondência exata é mais segura e fica ativada por padrão.",
        "summary_match_mode": "Correspondência de sistema: <b>{mode}</b><br>",
        "match_mode_exact": "nome exato",
        "match_mode_prefix": "prefixo com 3+ caracteres",
        "reason_prefix_ambiguous": "O prefixo do sistema é ambíguo",
        "monitor_failed": "O monitoramento foi interrompido por um erro interno:\n{error}",
        "monitor_restarting": "Reiniciando o monitoramento com a nova seleção de canais...",
        "help_monitor_title": "Ajuda de monitoramento",
        "help_monitor_body": "1. O PEARL tenta encontrar automaticamente a pasta Chatlogs do EVE.\n2. Marque um ou mais canais de chat para monitorar.\n3. Escolha um som para cada canal, clássico, dinheiro, sirene ou seu próprio .wav/.mp3.\n4. Clique em Iniciar monitoramento.\n5. Apenas mensagens escritas depois do início do monitoramento podem gerar alerta.\n\nDica: a seção avançada de dados é opcional. No uso normal, o banco do universo que já vem no app é suficiente.",
        "help_regions_title": "Ajuda de regiões",
        "help_regions_body": "Marque todas as regiões em que você quer comprar escalations. Qualquer sistema solar que pertença a uma região marcada passa a ser válido automaticamente.\n\nVocê pode pesquisar o nome da região, marcar os resultados visíveis e desmarcar os visíveis.\n\nSe preferir, pode deixar as regiões vazias e usar a aba Filtros para adicionar sistemas específicos manualmente.",
        "help_filters_title": "Ajuda de filtros",
        "help_filters_body": "Sistemas extras: sistemas aceitos mesmo que a região deles não esteja marcada.\nSistemas ignorados: sistemas que nunca devem alertar, mesmo que a região esteja marcada.\nPalavras obrigatórias: normalmente mantenha entradas como 10/10 e 10-10.\n\nSomente nome exato do sistema: modo mais seguro.\nSe desativado, o PEARL também reconhece prefixos únicos com 3 ou mais caracteres, por exemplo \"JQP\" para \"JQP-7K\".\n\nExemplo de mensagem: selling guristas 10-10 JQP 150m",
        "help_history_title": "Ajuda de histórico",
        "help_history_body": "A aba Histórico registra cada alerta que combinou com suas regras.\n\nAs colunas mostram horário, canal, sistema, região, autor e a mensagem completa.\n\nUse isso para confirmar quais alertas foram encontrados e em qual canal apareceram.",
    },
    "es": {
        "help_button": "¿Ayuda?",
        "advanced_show": "Opciones avanzadas de datos",
        "advanced_hide": "Ocultar opciones avanzadas de datos",
        "universe_info": "La base del universo ya viene incluida con la aplicación. La mayoría de los usuarios no necesita actualizarla manualmente. Usa el botón solo si quieres refrescar los datos locales del mapa desde la fuente oficial de EVE.",
        "choose_audio": "Elegir audio",
        "change_audio": "Cambiar audio",
        "audio_filter": "Archivos de audio (*.wav *.mp3);;Audio WAV (*.wav);;Audio MP3 (*.mp3)",
        "exact_system_match": "Solo nombre exacto del sistema",
        "prefix_match_hint": "Si desactivas la coincidencia exacta, la aplicación también acepta prefijos únicos de 3 o más caracteres, como \"JQP\" para \"JQP-7K\". La coincidencia exacta es más segura y está activada por defecto.",
        "summary_match_mode": "Coincidencia de sistema: <b>{mode}</b><br>",
        "match_mode_exact": "nombre exacto",
        "match_mode_prefix": "prefijo de 3+ caracteres",
        "reason_prefix_ambiguous": "El prefijo del sistema es ambiguo",
        "monitor_failed": "El monitoreo se detuvo por un error interno:\n{error}",
        "monitor_restarting": "Reiniciando el monitoreo con la nueva selección de canales...",
        "help_monitor_title": "Ayuda de monitoreo",
        "help_monitor_body": "1. PEARL intenta encontrar automáticamente la carpeta Chatlogs de EVE.\n2. Marca uno o varios canales de chat para monitorear.\n3. Elige un sonido para cada canal, clásico, dinero, sirena o tu propio .wav/.mp3.\n4. Haz clic en Iniciar monitoreo.\n5. Solo los mensajes escritos después del inicio pueden generar alertas.\n\nConsejo: la sección avanzada es opcional. En el uso normal, la base del universo incluida ya es suficiente.",
        "help_regions_title": "Ayuda de regiones",
        "help_regions_body": "Marca todas las regiones donde quieres comprar escalations. Cualquier sistema solar de una región marcada será válido automáticamente.\n\nPuedes buscar una región, marcar los resultados visibles y desmarcarlos.\n\nSi lo prefieres, deja las regiones vacías y usa la pestaña Filtros para añadir sistemas manualmente.",
        "help_filters_title": "Ayuda de filtros",
        "help_filters_body": "Sistemas extra: sistemas aceptados aunque su región no esté marcada.\nSistemas ignorados: sistemas que nunca deben alertar aunque su región esté marcada.\nPalabras obligatorias: normalmente mantén entradas como 10/10 y 10-10.\n\nSolo nombre exacto del sistema: modo más seguro.\nSi lo desactivas, PEARL también reconoce prefijos únicos de 3 o más caracteres, por ejemplo \"JQP\" para \"JQP-7K\".\n\nEjemplo de mensaje: selling guristas 10-10 JQP 150m",
        "help_history_title": "Ayuda del historial",
        "help_history_body": "La pestaña Historial registra cada alerta que coincida con tus reglas.\n\nLas columnas muestran hora, canal, sistema, región, autor y el mensaje completo.\n\nÚsala para confirmar qué alertas se encontraron y en qué canal aparecieron.",
    },
    "fr": {
        "help_button": "Aide ?",
        "advanced_show": "Options avancées de données",
        "advanced_hide": "Masquer les options avancées de données",
        "universe_info": "La base de données de l'univers est déjà incluse dans l'application. La plupart des utilisateurs n'ont pas besoin de la mettre à jour manuellement. Utilisez ce bouton seulement si vous souhaitez rafraîchir les données locales de la carte depuis la source officielle d'EVE.",
        "choose_audio": "Choisir un audio",
        "change_audio": "Changer l'audio",
        "audio_filter": "Fichiers audio (*.wav *.mp3);;Audio WAV (*.wav);;Audio MP3 (*.mp3)",
        "exact_system_match": "Nom exact du système uniquement",
        "prefix_match_hint": "Si la correspondance exacte est désactivée, l'application accepte aussi les préfixes uniques de 3 caractères ou plus, par exemple \"JQP\" pour \"JQP-7K\". La correspondance exacte est plus sûre et activée par défaut.",
        "summary_match_mode": "Correspondance du système : <b>{mode}</b><br>",
        "match_mode_exact": "nom exact",
        "match_mode_prefix": "préfixe de 3+ caractères",
        "reason_prefix_ambiguous": "Le préfixe du système est ambigu",
        "monitor_failed": "La surveillance s'est arrêtée à cause d'une erreur interne :\n{error}",
        "monitor_restarting": "Redémarrage de la surveillance avec la nouvelle sélection de canaux...",
        "help_monitor_title": "Aide de surveillance",
        "help_monitor_body": "1. PEARL essaie de trouver automatiquement le dossier Chatlogs d'EVE.\n2. Cochez un ou plusieurs canaux à surveiller.\n3. Choisissez un son pour chaque canal, classique, argent, sirène ou votre propre fichier .wav/.mp3.\n4. Cliquez sur Démarrer la surveillance.\n5. Seuls les messages écrits après le démarrage peuvent déclencher une alerte.\n\nConseil : la section avancée est facultative. En usage normal, la base de données incluse suffit.",
        "help_regions_title": "Aide des régions",
        "help_regions_body": "Cochez toutes les régions où vous voulez acheter des escalations. Tout système solaire appartenant à une région cochée devient valide automatiquement.\n\nVous pouvez rechercher une région, cocher les résultats visibles et les décocher.\n\nSi vous préférez, laissez les régions vides et utilisez l'onglet Filtres pour ajouter des systèmes manuellement.",
        "help_filters_title": "Aide des filtres",
        "help_filters_body": "Systèmes supplémentaires : systèmes acceptés même si leur région n'est pas cochée.\nSystèmes ignorés : systèmes qui ne doivent jamais déclencher d'alerte même si leur région est cochée.\nMots obligatoires : gardez en général des entrées comme 10/10 et 10-10.\n\nNom exact du système uniquement : mode le plus sûr.\nSi vous le désactivez, PEARL reconnaît aussi les préfixes uniques de 3 caractères ou plus, par exemple \"JQP\" pour \"JQP-7K\".\n\nExemple de message : selling guristas 10-10 JQP 150m",
        "help_history_title": "Aide de l'historique",
        "help_history_body": "L'onglet Historique enregistre chaque alerte correspondant à vos règles.\n\nLes colonnes affichent l'heure, le canal, le système, la région, l'auteur et le message complet.\n\nUtilisez-le pour confirmer quelles alertes ont été trouvées et dans quel canal elles sont apparues.",
    },
    "de": {
        "help_button": "Hilfe?",
        "advanced_show": "Erweiterte Datenoptionen",
        "advanced_hide": "Erweiterte Datenoptionen ausblenden",
        "universe_info": "Die Universumsdatenbank ist bereits in der App enthalten. Die meisten Nutzer müssen sie nicht manuell aktualisieren. Verwende die Schaltfläche nur, wenn du die lokalen Kartendaten aus der offiziellen EVE-Quelle aktualisieren möchtest.",
        "choose_audio": "Audio wählen",
        "change_audio": "Audio ändern",
        "audio_filter": "Audiodateien (*.wav *.mp3);;WAV-Audio (*.wav);;MP3-Audio (*.mp3)",
        "exact_system_match": "Nur exakter Systemname",
        "prefix_match_hint": "Wenn die exakte Übereinstimmung deaktiviert ist, akzeptiert die App auch eindeutige Präfixe mit 3 oder mehr Zeichen, zum Beispiel \"JQP\" für \"JQP-7K\". Die exakte Übereinstimmung ist sicherer und standardmäßig aktiviert.",
        "summary_match_mode": "Systemabgleich: <b>{mode}</b><br>",
        "match_mode_exact": "exakter Name",
        "match_mode_prefix": "Präfix mit 3+ Zeichen",
        "reason_prefix_ambiguous": "Das Systempräfix ist mehrdeutig",
        "monitor_failed": "Die Überwachung wurde wegen eines internen Fehlers gestoppt:\n{error}",
        "monitor_restarting": "Überwachung wird mit der neuen Kanalauswahl neu gestartet...",
        "help_monitor_title": "Hilfe zur Überwachung",
        "help_monitor_body": "1. PEARL versucht automatisch den EVE-Chatlogs-Ordner zu finden.\n2. Markiere einen oder mehrere Chatkanäle zur Überwachung.\n3. Wähle für jeden Kanal einen Ton, klassisch, Geld, Sirene oder eine eigene .wav/.mp3-Datei.\n4. Klicke auf Überwachung starten.\n5. Nur Nachrichten, die nach dem Start geschrieben wurden, können einen Alarm auslösen.\n\nTipp: Der erweiterte Datenbereich ist optional. Im normalen Einsatz reicht die bereits enthaltene Universumsdatenbank aus.",
        "help_regions_title": "Hilfe zu Regionen",
        "help_regions_body": "Wähle alle Regionen aus, in denen du Escalations kaufen möchtest. Jedes Sonnensystem in einer ausgewählten Region wird automatisch gültig.\n\nDu kannst nach einem Regionsnamen suchen, sichtbare Ergebnisse markieren und wieder entfernen.\n\nWenn du möchtest, lasse die Regionen leer und füge im Reiter Filter einzelne Systeme manuell hinzu.",
        "help_filters_title": "Hilfe zu Filtern",
        "help_filters_body": "Zusätzliche Systeme: Systeme, die auch ohne ausgewählte Region akzeptiert werden.\nIgnorierte Systeme: Systeme, die niemals einen Alarm auslösen sollen, auch wenn ihre Region ausgewählt ist.\nPflichtwörter: In der Regel Einträge wie 10/10 und 10-10 beibehalten.\n\nNur exakter Systemname: sicherster Modus.\nWenn deaktiviert, erkennt PEARL auch eindeutige Präfixe mit 3 oder mehr Zeichen, zum Beispiel \"JQP\" für \"JQP-7K\".\n\nBeispielnachricht: selling guristas 10-10 JQP 150m",
        "help_history_title": "Hilfe zum Verlauf",
        "help_history_body": "Der Reiter Verlauf speichert jeden Alarm, der zu deinen Regeln passt.\n\nDie Spalten zeigen Uhrzeit, Kanal, System, Region, Autor und die komplette Nachricht.\n\nSo kannst du prüfen, welche Alarme gefunden wurden und in welchem Kanal sie erschienen sind.",
    },
    "it": {
        "help_button": "Aiuto?",
        "advanced_show": "Opzioni avanzate dati",
        "advanced_hide": "Nascondi opzioni avanzate dati",
        "universe_info": "Il database dell'universo è già incluso nell'applicazione. La maggior parte degli utenti non deve aggiornarlo manualmente. Usa questo pulsante solo se vuoi aggiornare i dati locali della mappa dalla fonte ufficiale di EVE.",
        "choose_audio": "Scegli audio",
        "change_audio": "Cambia audio",
        "audio_filter": "File audio (*.wav *.mp3);;Audio WAV (*.wav);;Audio MP3 (*.mp3)",
        "exact_system_match": "Solo nome esatto del sistema",
        "prefix_match_hint": "Se la corrispondenza esatta è disattivata, l'app accetta anche prefissi univoci di 3 o più caratteri, per esempio \"JQP\" per \"JQP-7K\". La corrispondenza esatta è più sicura ed è attiva per impostazione predefinita.",
        "summary_match_mode": "Corrispondenza sistema: <b>{mode}</b><br>",
        "match_mode_exact": "nome esatto",
        "match_mode_prefix": "prefisso di 3+ caratteri",
        "reason_prefix_ambiguous": "Il prefisso del sistema è ambiguo",
        "monitor_failed": "Il monitoraggio è stato interrotto a causa di un errore interno:\n{error}",
        "monitor_restarting": "Riavvio del monitoraggio con la nuova selezione dei canali...",
        "help_monitor_title": "Aiuto monitoraggio",
        "help_monitor_body": "1. PEARL prova a trovare automaticamente la cartella Chatlogs di EVE.\n2. Seleziona uno o più canali chat da monitorare.\n3. Scegli un suono per ogni canale, classico, denaro, sirena o un tuo file .wav/.mp3.\n4. Fai clic su Avvia monitoraggio.\n5. Solo i messaggi scritti dopo l'avvio possono generare avvisi.\n\nSuggerimento: la sezione avanzata è facoltativa. Nell'uso normale basta il database dell'universo già incluso.",
        "help_regions_title": "Aiuto regioni",
        "help_regions_body": "Seleziona tutte le regioni in cui vuoi comprare escalation. Qualsiasi sistema solare appartenente a una regione selezionata diventa valido automaticamente.\n\nPuoi cercare il nome di una regione, selezionare i risultati visibili e deselezionarli.\n\nSe preferisci, lascia vuote le regioni e usa la scheda Filtri per aggiungere manualmente sistemi specifici.",
        "help_filters_title": "Aiuto filtri",
        "help_filters_body": "Sistemi extra: sistemi accettati anche se la loro regione non è selezionata.\nSistemi ignorati: sistemi che non devono mai generare avvisi, anche se la loro regione è selezionata.\nParole obbligatorie: normalmente mantieni voci come 10/10 e 10-10.\n\nSolo nome esatto del sistema: modalità più sicura.\nSe disattivata, PEARL riconosce anche prefissi univoci di 3 o più caratteri, per esempio \"JQP\" per \"JQP-7K\".\n\nEsempio di messaggio: selling guristas 10-10 JQP 150m",
        "help_history_title": "Aiuto cronologia",
        "help_history_body": "La scheda Cronologia registra ogni avviso che corrisponde alle tue regole.\n\nLe colonne mostrano ora, canale, sistema, regione, autore e messaggio completo.\n\nUsala per confermare quali avvisi sono stati trovati e in quale canale sono comparsi.",
    },
    "ru": {
        "help_button": "Помощь?",
        "advanced_show": "Расширенные параметры данных",
        "advanced_hide": "Скрыть расширенные параметры данных",
        "universe_info": "База данных вселенной уже включена в приложение. Большинству пользователей не нужно обновлять её вручную. Используйте эту кнопку только если хотите обновить локальные данные карты из официального источника EVE.",
        "choose_audio": "Выбрать аудио",
        "change_audio": "Сменить аудио",
        "audio_filter": "Аудиофайлы (*.wav *.mp3);;WAV-аудио (*.wav);;MP3-аудио (*.mp3)",
        "exact_system_match": "Только точное имя системы",
        "prefix_match_hint": "Если точное совпадение отключено, приложение также принимает уникальные префиксы из 3 и более символов, например \"JQP\" для \"JQP-7K\". Точное совпадение безопаснее и включено по умолчанию.",
        "summary_match_mode": "Совпадение системы: <b>{mode}</b><br>",
        "match_mode_exact": "точное имя",
        "match_mode_prefix": "префикс из 3+ символов",
        "reason_prefix_ambiguous": "Префикс системы неоднозначен",
        "monitor_failed": "Мониторинг остановлен из-за внутренней ошибки:\n{error}",
        "monitor_restarting": "Мониторинг перезапускается с новым выбором каналов...",
        "help_monitor_title": "Помощь по мониторингу",
        "help_monitor_body": "1. PEARL автоматически пытается найти папку Chatlogs EVE.\n2. Отметьте один или несколько чат-каналов для мониторинга.\n3. Выберите звук для каждого канала: классический, денежный, сирена или собственный файл .wav/.mp3.\n4. Нажмите Начать мониторинг.\n5. Только сообщения, написанные после запуска, могут вызвать оповещение.\n\nСовет: расширенный раздел данных необязателен. Для обычного использования достаточно уже включённой базы вселенной.",
        "help_regions_title": "Помощь по регионам",
        "help_regions_body": "Отметьте все регионы, в которых вы хотите покупать escalations. Любая солнечная система из отмеченного региона автоматически становится допустимой.\n\nВы можете искать регион по имени, отмечать видимые результаты и снимать отметку с видимых.\n\nПри желании можно оставить регионы пустыми и добавить нужные системы вручную на вкладке Фильтры.",
        "help_filters_title": "Помощь по фильтрам",
        "help_filters_body": "Дополнительные системы: системы, которые принимаются даже если их регион не отмечен.\nИгнорируемые системы: системы, которые никогда не должны вызывать сигнал, даже если их регион отмечен.\nОбязательные слова: обычно стоит оставить записи вроде 10/10 и 10-10.\n\nТолько точное имя системы: самый безопасный режим.\nЕсли отключить, PEARL также распознаёт уникальные префиксы из 3 и более символов, например \"JQP\" для \"JQP-7K\".\n\nПример сообщения: selling guristas 10-10 JQP 150m",
        "help_history_title": "Помощь по истории",
        "help_history_body": "Вкладка История записывает каждое оповещение, которое совпало с вашими правилами.\n\nСтолбцы показывают время, канал, систему, регион, автора и полный текст сообщения.\n\nИспользуйте её, чтобы проверить, какие оповещения были найдены и в каком канале они появились.",
    },
    "zh-CN": {
        "help_button": "帮助？",
        "advanced_show": "高级数据选项",
        "advanced_hide": "隐藏高级数据选项",
        "universe_info": "宇宙数据库已经随应用一起提供。大多数用户不需要手动更新它。只有在你想从 EVE 官方来源刷新本地地图数据时，才需要使用下面的按钮。",
        "choose_audio": "选择音频",
        "change_audio": "更换音频",
        "audio_filter": "音频文件 (*.wav *.mp3);;WAV 音频 (*.wav);;MP3 音频 (*.mp3)",
        "exact_system_match": "仅精确系统名称",
        "prefix_match_hint": "如果关闭精确匹配，应用也可以接受 3 个或更多字符的唯一前缀，例如用 \"JQP\" 匹配 \"JQP-7K\"。精确匹配更安全，并且默认开启。",
        "summary_match_mode": "星系匹配方式：<b>{mode}</b><br>",
        "match_mode_exact": "精确名称",
        "match_mode_prefix": "3 个以上字符前缀",
        "reason_prefix_ambiguous": "星系前缀不明确",
        "monitor_failed": "由于内部错误，监控已停止：\n{error}",
        "monitor_restarting": "正在使用新的频道选择重新启动监控...",
        "help_monitor_title": "监控帮助",
        "help_monitor_body": "1. PEARL 会自动尝试找到 EVE 的 Chatlogs 文件夹。\n2. 勾选一个或多个要监控的聊天频道。\n3. 为每个频道选择提示音，可用经典、金钱、警报或你自己的 .wav/.mp3。\n4. 点击开始监控。\n5. 只有在开始监控之后写入的新消息才会触发提醒。\n\n提示：高级数据部分是可选的。正常使用时，应用自带的宇宙数据库已经足够。",
        "help_regions_title": "区域帮助",
        "help_regions_body": "选择你想购买 escalation 的所有区域。属于已选区域的任何太阳系都会自动变为有效目标。\n\n你可以搜索区域名称、勾选当前可见结果，也可以清除可见结果。\n\n如果愿意，你也可以不选区域，而是在筛选标签页中手动添加特定星系。",
        "help_filters_title": "筛选帮助",
        "help_filters_body": "额外星系：即使其区域未被选中，也要接受的星系。\n忽略星系：即使其区域已被选中，也永远不要触发提醒的星系。\n必需词语：通常保留 10/10 和 10-10 这样的条目即可。\n\n仅精确系统名称：最安全的模式。\n如果关闭，PEARL 也会识别 3 个或更多字符的唯一前缀，例如用 \"JQP\" 匹配 \"JQP-7K\"。\n\n示例消息：selling guristas 10-10 JQP 150m",
        "help_history_title": "历史帮助",
        "help_history_body": "历史标签页会记录每一条符合规则的提醒。\n\n列会显示时间、频道、星系、区域、作者以及完整消息。\n\n你可以用它来确认哪些提醒被发现，以及它们出现在哪个频道中。",
    },
}

_PLACEHOLDER_REFRESH = {
    "en": {"extra_placeholder": "JQP-7K\nL4M-N2"},
    "pt-BR": {"extra_placeholder": "JQP-7K\nL4M-N2"},
    "es": {"extra_placeholder": "JQP-7K\nL4M-N2"},
    "fr": {"extra_placeholder": "JQP-7K\nL4M-N2"},
    "de": {"extra_placeholder": "JQP-7K\nL4M-N2"},
    "it": {"extra_placeholder": "JQP-7K\nL4M-N2"},
    "ru": {"extra_placeholder": "JQP-7K\nL4M-N2"},
    "zh-CN": {"extra_placeholder": "JQP-7K\nL4M-N2"},
}

EN.update(_ADDITIONAL_TRANSLATIONS["en"])
for _language, _values in _ADDITIONAL_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _values in _PLACEHOLDER_REFRESH.items():
    TRANSLATIONS[_language].update(_values)


_V033_TRANSLATIONS = {
    "en": {
        "donate_label": "Enjoying the app? Donate ISK to the creator.",
        "donate_button": "Donate to Plunder Skol",
        "map_download_prompt_title": "Public map data",
        "map_download_prompt_body": "Public map data has not been downloaded. Would you like to download it now?\n\nWithout this download, the Regions tab will remain empty. You can download or update it at any time under Advanced data options.\n\nEstimated download: {size}.",
        "map_download_required_status": "Public map data is missing. Use Advanced data options to download it.",
        "map_download_required_title": "Map data required",
        "map_download_required_body": "The Regions tab will remain empty until public map data is downloaded.",
        "universe_info": "Public EVE map data is stored locally after the first download. Use this area to download it for the first time or refresh it later from the official EVE source.",
        "help_monitor_body": "1. PEARL automatically tries to find the EVE Chatlogs folder.\n2. Mark one or more chat channels to monitor.\n3. Choose a sound for each channel, classic, money, siren, or your own .wav/.mp3.\n4. Click Start monitoring.\n5. Only messages written after monitoring starts can trigger alerts.\n\nPublic map data is requested on first use. If you skip it, the Regions tab remains empty until you download it under Advanced data options.",
    },
    "pt-BR": {
        "donate_label": "Gostou do app? Doe ISK para o criador.",
        "donate_button": "Doar para Plunder Skol",
        "map_download_prompt_title": "Dados públicos do mapa",
        "map_download_prompt_body": "Os dados públicos do mapa ainda não foram baixados. Deseja baixar agora?\n\nSem esse download, a aba Regiões não mostrará nenhuma opção. Você pode baixar ou atualizar os dados a qualquer momento em Opções avançadas de dados.\n\nDownload estimado: {size}.",
        "map_download_required_status": "Os dados públicos do mapa não foram baixados. Use as opções avançadas para baixar.",
        "map_download_required_title": "Dados do mapa necessários",
        "map_download_required_body": "A aba Regiões ficará vazia até que os dados públicos do mapa sejam baixados.",
        "universe_info": "Os dados públicos do mapa do EVE ficam salvos localmente após o primeiro download. Use esta área para baixá-los pela primeira vez ou atualizá-los depois pela fonte oficial do EVE.",
        "help_monitor_body": "1. O PEARL tenta encontrar automaticamente a pasta Chatlogs do EVE.\n2. Marque um ou mais canais de chat para monitorar.\n3. Escolha um som para cada canal, clássico, dinheiro, sirene ou seu próprio .wav/.mp3.\n4. Clique em Iniciar monitoramento.\n5. Apenas mensagens escritas depois do início do monitoramento podem gerar alerta.\n\nOs dados públicos do mapa são solicitados no primeiro uso. Se você ignorar, a aba Regiões ficará vazia até o download nas Opções avançadas de dados.",
    },
    "es": {
        "donate_label": "¿Te gusta la aplicación? Dona ISK al creador.",
        "donate_button": "Donar a Plunder Skol",
        "map_download_prompt_title": "Datos públicos del mapa",
        "map_download_prompt_body": "Los datos públicos del mapa todavía no se han descargado. ¿Quieres descargarlos ahora?\n\nSin esta descarga, la pestaña Regiones permanecerá vacía. Puedes descargarlos o actualizarlos en cualquier momento en Opciones avanzadas de datos.\n\nDescarga estimada: {size}.",
        "map_download_required_status": "Faltan los datos públicos del mapa. Usa las opciones avanzadas para descargarlos.",
        "map_download_required_title": "Se necesitan datos del mapa",
        "map_download_required_body": "La pestaña Regiones permanecerá vacía hasta que se descarguen los datos públicos del mapa.",
        "universe_info": "Los datos públicos del mapa de EVE se guardan localmente después de la primera descarga. Usa esta sección para descargarlos por primera vez o actualizarlos desde la fuente oficial de EVE.",
        "help_monitor_body": "1. PEARL intenta encontrar automáticamente la carpeta Chatlogs de EVE.\n2. Marca uno o varios canales de chat para monitorear.\n3. Elige un sonido para cada canal, clásico, dinero, sirena o tu propio .wav/.mp3.\n4. Haz clic en Iniciar monitoreo.\n5. Solo los mensajes escritos después del inicio pueden generar alertas.\n\nLos datos públicos del mapa se solicitan en el primer uso. Si los omites, la pestaña Regiones permanecerá vacía hasta descargarlos en Opciones avanzadas de datos.",
    },
    "fr": {
        "donate_label": "Vous aimez l'application ? Donnez des ISK au créateur.",
        "donate_button": "Donner à Plunder Skol",
        "map_download_prompt_title": "Données publiques de la carte",
        "map_download_prompt_body": "Les données publiques de la carte n'ont pas encore été téléchargées. Voulez-vous les télécharger maintenant ?\n\nSans ce téléchargement, l'onglet Régions restera vide. Vous pouvez les télécharger ou les mettre à jour à tout moment dans les options avancées de données.\n\nTéléchargement estimé : {size}.",
        "map_download_required_status": "Les données publiques de la carte sont absentes. Utilisez les options avancées pour les télécharger.",
        "map_download_required_title": "Données de carte nécessaires",
        "map_download_required_body": "L'onglet Régions restera vide jusqu'au téléchargement des données publiques de la carte.",
        "universe_info": "Les données publiques de la carte EVE sont enregistrées localement après le premier téléchargement. Utilisez cette zone pour les télécharger ou les actualiser depuis la source officielle d'EVE.",
        "help_monitor_body": "1. PEARL essaie de trouver automatiquement le dossier Chatlogs d'EVE.\n2. Cochez un ou plusieurs canaux à surveiller.\n3. Choisissez un son pour chaque canal, classique, argent, sirène ou votre propre fichier .wav/.mp3.\n4. Cliquez sur Démarrer la surveillance.\n5. Seuls les messages écrits après le démarrage peuvent déclencher une alerte.\n\nLes données publiques de la carte sont proposées au premier lancement. Si vous les ignorez, l'onglet Régions restera vide jusqu'au téléchargement dans les options avancées.",
    },
    "de": {
        "donate_label": "Gefällt dir die App? Spende dem Ersteller ISK.",
        "donate_button": "An Plunder Skol spenden",
        "map_download_prompt_title": "Öffentliche Kartendaten",
        "map_download_prompt_body": "Die öffentlichen Kartendaten wurden noch nicht heruntergeladen. Möchtest du sie jetzt herunterladen?\n\nOhne diesen Download bleibt der Reiter Regionen leer. Du kannst die Daten jederzeit unter Erweiterte Datenoptionen herunterladen oder aktualisieren.\n\nGeschätzter Download: {size}.",
        "map_download_required_status": "Öffentliche Kartendaten fehlen. Lade sie über die erweiterten Datenoptionen herunter.",
        "map_download_required_title": "Kartendaten erforderlich",
        "map_download_required_body": "Der Reiter Regionen bleibt leer, bis die öffentlichen Kartendaten heruntergeladen wurden.",
        "universe_info": "Die öffentlichen EVE-Kartendaten werden nach dem ersten Download lokal gespeichert. Hier kannst du sie erstmals herunterladen oder später aus der offiziellen EVE-Quelle aktualisieren.",
        "help_monitor_body": "1. PEARL versucht automatisch den EVE-Chatlogs-Ordner zu finden.\n2. Markiere einen oder mehrere Chatkanäle zur Überwachung.\n3. Wähle für jeden Kanal einen Ton, klassisch, Geld, Sirene oder eine eigene .wav/.mp3-Datei.\n4. Klicke auf Überwachung starten.\n5. Nur Nachrichten, die nach dem Start geschrieben wurden, können einen Alarm auslösen.\n\nDie öffentlichen Kartendaten werden beim ersten Start angeboten. Wenn du überspringst, bleibt der Reiter Regionen leer, bis du sie unter Erweiterte Datenoptionen herunterlädst.",
    },
    "it": {
        "donate_label": "Ti piace l'app? Dona ISK al creatore.",
        "donate_button": "Dona a Plunder Skol",
        "map_download_prompt_title": "Dati pubblici della mappa",
        "map_download_prompt_body": "I dati pubblici della mappa non sono ancora stati scaricati. Vuoi scaricarli ora?\n\nSenza questo download, la scheda Regioni resterà vuota. Puoi scaricarli o aggiornarli in qualsiasi momento nelle Opzioni avanzate dati.\n\nDownload stimato: {size}.",
        "map_download_required_status": "Mancano i dati pubblici della mappa. Usa le opzioni avanzate per scaricarli.",
        "map_download_required_title": "Dati della mappa necessari",
        "map_download_required_body": "La scheda Regioni resterà vuota finché non verranno scaricati i dati pubblici della mappa.",
        "universe_info": "I dati pubblici della mappa EVE vengono salvati localmente dopo il primo download. Usa questa sezione per scaricarli o aggiornarli dalla fonte ufficiale di EVE.",
        "help_monitor_body": "1. PEARL prova a trovare automaticamente la cartella Chatlogs di EVE.\n2. Seleziona uno o più canali chat da monitorare.\n3. Scegli un suono per ogni canale, classico, denaro, sirena o un tuo file .wav/.mp3.\n4. Fai clic su Avvia monitoraggio.\n5. Solo i messaggi scritti dopo l'avvio possono generare avvisi.\n\nI dati pubblici della mappa vengono richiesti al primo utilizzo. Se li salti, la scheda Regioni resterà vuota fino al download nelle Opzioni avanzate dati.",
    },
    "ru": {
        "donate_label": "Понравилось приложение? Пожертвуйте ISK создателю.",
        "donate_button": "Пожертвовать Plunder Skol",
        "map_download_prompt_title": "Публичные данные карты",
        "map_download_prompt_body": "Публичные данные карты ещё не загружены. Загрузить их сейчас?\n\nБез этой загрузки вкладка Регионы останется пустой. Данные можно загрузить или обновить в любое время в расширенных параметрах данных.\n\nПримерный объём загрузки: {size}.",
        "map_download_required_status": "Публичные данные карты отсутствуют. Загрузите их в расширенных параметрах.",
        "map_download_required_title": "Требуются данные карты",
        "map_download_required_body": "Вкладка Регионы останется пустой, пока публичные данные карты не будут загружены.",
        "universe_info": "Публичные данные карты EVE сохраняются локально после первой загрузки. Используйте этот раздел для первой загрузки или последующего обновления из официального источника EVE.",
        "help_monitor_body": "1. PEARL автоматически пытается найти папку Chatlogs EVE.\n2. Отметьте один или несколько чат-каналов для мониторинга.\n3. Выберите звук для каждого канала: классический, денежный, сирена или собственный файл .wav/.mp3.\n4. Нажмите Начать мониторинг.\n5. Только сообщения, написанные после запуска, могут вызвать оповещение.\n\nПубличные данные карты предлагаются при первом запуске. Если пропустить загрузку, вкладка Регионы останется пустой до загрузки в расширенных параметрах.",
    },
    "zh-CN": {
        "donate_label": "喜欢这个应用吗？向创作者捐赠 ISK。",
        "donate_button": "捐赠给 Plunder Skol",
        "map_download_prompt_title": "公共地图数据",
        "map_download_prompt_body": "公共地图数据尚未下载。是否现在下载？\n\n如果不下载，区域标签页将不会显示任何内容。你可以随时在高级数据选项中下载或更新这些数据。\n\n预计下载大小：{size}。",
        "map_download_required_status": "缺少公共地图数据。请在高级数据选项中下载。",
        "map_download_required_title": "需要地图数据",
        "map_download_required_body": "在下载公共地图数据之前，区域标签页将保持为空。",
        "universe_info": "首次下载后，EVE 公共地图数据会保存在本地。你可以在这里首次下载，或之后从 EVE 官方来源更新数据。",
        "help_monitor_body": "1. PEARL 会自动尝试找到 EVE 的 Chatlogs 文件夹。\n2. 勾选一个或多个要监控的聊天频道。\n3. 为每个频道选择提示音，可用经典、金钱、警报或你自己的 .wav/.mp3。\n4. 点击开始监控。\n5. 只有在开始监控之后写入的新消息才会触发提醒。\n\n首次使用时会询问是否下载公共地图数据。如果跳过，区域标签页将保持为空，直到在高级数据选项中完成下载。",
    },
}

EN.update(_V033_TRANSLATIONS["en"])
for _language, _values in _V033_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)


_V033_BUTTON_TRANSLATIONS = {
    "en": {"download_now": "Download now", "not_now": "Not now"},
    "pt-BR": {"download_now": "Baixar agora", "not_now": "Agora não"},
    "es": {"download_now": "Descargar ahora", "not_now": "Ahora no"},
    "fr": {"download_now": "Télécharger maintenant", "not_now": "Pas maintenant"},
    "de": {"download_now": "Jetzt herunterladen", "not_now": "Nicht jetzt"},
    "it": {"download_now": "Scarica ora", "not_now": "Non ora"},
    "ru": {"download_now": "Загрузить сейчас", "not_now": "Не сейчас"},
    "zh-CN": {"download_now": "立即下载", "not_now": "暂不下载"},
}

EN.update(_V033_BUTTON_TRANSLATIONS["en"])
for _language, _values in _V033_BUTTON_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)


_V034_TRANSLATIONS = {
    "en": {
        "start_monitoring_attention": "CLICK HERE TO START MONITORING",
        "play": "Play",
        "column_test": "Play",
        "show_private_channels": "Show detected private chats",
        "clear_private_channels": "Clear saved private chats",
        "private_channels_cleared": "{count} private chat(s) removed from the saved list.",
        "show_special_regions": "Show special, wormhole and unavailable map regions",
        "history_offer": "Offer summary",
        "tray_open": "Open PEARL - Plunder's Escalation Alerts, Routes and Locals",
        "tray_active_title": "PEARL - Plunder's Escalation Alerts, Routes and Locals is still active",
    },
    "pt-BR": {
        "start_monitoring_attention": "CLIQUE AQUI PARA INICIAR O MONITORAMENTO",
        "play": "Tocar",
        "column_test": "Tocar",
        "show_private_channels": "Mostrar chats privados detectados",
        "clear_private_channels": "Limpar privados salvos",
        "private_channels_cleared": "{count} chat(s) privado(s) removido(s) da lista salva.",
        "show_special_regions": "Mostrar regiões especiais, wormholes e mapas indisponíveis",
        "history_offer": "Resumo da oferta",
        "tray_open": "Abrir PEARL - Plunder's Escalation Alerts, Routes and Locals",
        "tray_active_title": "PEARL - Plunder's Escalation Alerts, Routes and Locals continua ativo",
    },
}

EN.update(_V034_TRANSLATIONS["en"])
for _language, _values in _V034_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V034_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V035_TRANSLATIONS = {
    "en": {
        "tab_my_escalations": "My Escalations",
        "advanced_data_title": "Advanced universe data options",
        "history_actions": "Actions",
        "buy_system": "Buy {system}",
        "purchase_settings": "Purchase settings",
        "default_purchase_price": "Default purchase price:",
        "my_status": "Status",
        "my_status_purchased": "Purchased",
        "my_status_completed": "Completed",
        "my_status_failed": "Failed",
        "my_seller": "Seller",
        "my_purchased_at": "Purchased at",
        "my_paid": "Paid",
        "my_loot": "Loot",
        "my_profit": "Profit",
        "confirm_purchase_title": "Add to My Escalations",
        "confirm_purchase_price": "How much did you pay for the escalation in {system}? (millions of ISK)",
        "purchase_added": "{system} was added to My Escalations.",
        "remove": "Remove",
        "remove_escalation_title": "Remove escalation",
        "remove_escalation_body": "Remove this escalation from your records?",
        "profit_summary": "{count} escalation(s) | Invested: {paid} M ISK | Loot: {loot} M ISK | Profit: {profit} M ISK",
    },
    "pt-BR": {
        "tab_my_escalations": "Minhas Escalations",
        "advanced_data_title": "Opções avançadas dos dados do universo",
        "history_actions": "Ações",
        "buy_system": "Comprar {system}",
        "purchase_settings": "Configurações de compra",
        "default_purchase_price": "Preço padrão de compra:",
        "my_status": "Status",
        "my_status_purchased": "Comprada",
        "my_status_completed": "Concluída",
        "my_status_failed": "Falhou",
        "my_seller": "Vendedor",
        "my_purchased_at": "Comprada em",
        "my_paid": "Pago",
        "my_loot": "Drop",
        "my_profit": "Lucro",
        "confirm_purchase_title": "Adicionar às Minhas Escalations",
        "confirm_purchase_price": "Quanto você pagou pela escalation em {system}? (milhões de ISK)",
        "purchase_added": "{system} foi adicionada às Minhas Escalations.",
        "remove": "Remover",
        "remove_escalation_title": "Remover escalation",
        "remove_escalation_body": "Remover esta escalation dos seus registros?",
        "profit_summary": "{count} escalation(s) | Investido: {paid} M ISK | Drop: {loot} M ISK | Lucro: {profit} M ISK",
    },
}

EN.update(_V035_TRANSLATIONS["en"])
for _language, _values in _V035_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V035_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V036_TRANSLATIONS = {
    "en": {
        "move_system": "Move {system}",
        "default_purchase_price": "Default purchase price (M ISK):",
        "my_paid": "Paid (M ISK)",
        "my_loot": "Loot (M ISK)",
        "confirm_purchase_title": "Move to My Escalations",
        "confirm_purchase_price": (
            "This only creates a local record inside PEARL. It does NOT buy anything in EVE "
            "and does NOT send a message to the seller.\n\n"
            "Amount paid for {system}, in millions of ISK:"
        ),
        "purchase_added": "{system} was moved to My Escalations.",
        "invalid_money_title": "Invalid amount",
        "invalid_money_body": "Enter only a number. You may use a comma or a period for decimals.",
    },
    "pt-BR": {
        "move_system": "Mover {system}",
        "default_purchase_price": "Preço padrão de compra (M ISK):",
        "my_paid": "Pago (M ISK)",
        "my_loot": "Drop (M ISK)",
        "confirm_purchase_title": "Mover para Minhas Escalations",
        "confirm_purchase_price": (
            "Esta ação apenas cria um registro local dentro do PEARL. Ela NÃO compra nada no EVE "
            "e NÃO envia mensagem ao vendedor.\n\n"
            "Valor pago por {system}, em milhões de ISK:"
        ),
        "purchase_added": "{system} foi movida para Minhas Escalations.",
        "invalid_money_title": "Valor inválido",
        "invalid_money_body": "Digite apenas um número. Você pode usar vírgula ou ponto nos decimais.",
    },
}

EN.update(_V036_TRANSLATIONS["en"])
for _language, _values in _V036_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V036_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V037_TRANSLATIONS = {
    "en": {
        "history_state_ready": "Acquired",
        "history_state_in_progress": "In progress",
        "history_state_completed": "Completed",
        "history_state_failed": "Failed",
        "history_move_tooltip": "Mark {system} as acquired and move it to My Escalations.",
        "confirm_move_detected_price": (
            "This only creates a local record inside PEARL. It does NOT buy anything in EVE "
            "and does NOT send a message to the seller.\n\n"
            "Detected price for {system}: {price} M ISK.\n"
            "Move it to My Escalations?"
        ),
        "my_remaining": "Time remaining",
        "my_expires_at": "Approx. expiration",
        "timer_expired": "Expired",
        "timer_hours_minutes": "{hours}h {minutes}m",
        "timer_minutes": "{minutes}m",
        "investment_label": "INVESTMENT",
        "loot_label": "LOOT",
        "profit_label": "PROFIT",
    },
    "pt-BR": {
        "history_state_ready": "Adquirida",
        "history_state_in_progress": "Em progresso",
        "history_state_completed": "Concluída",
        "history_state_failed": "Falhou",
        "history_move_tooltip": "Marcar {system} como adquirida e mover para Minhas Escalations.",
        "confirm_move_detected_price": (
            "Esta ação apenas cria um registro local dentro do PEARL. Ela NÃO compra nada no EVE "
            "e NÃO envia mensagem ao vendedor.\n\n"
            "Preço identificado para {system}: {price} M ISK.\n"
            "Mover para Minhas Escalations?"
        ),
        "my_remaining": "Tempo restante",
        "my_expires_at": "Expira aproximadamente",
        "timer_expired": "Expirada",
        "timer_hours_minutes": "{hours}h {minutes}min",
        "timer_minutes": "{minutes}min",
        "investment_label": "INVESTIMENTO",
        "loot_label": "DROP",
        "profit_label": "LUCRO",
    },
}

EN.update(_V037_TRANSLATIONS["en"])
for _language, _values in _V037_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V037_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V038_TRANSLATIONS = {
    "en": {
        "history_state_ready": "Acquire",
        "history_move_tooltip": "Add {system} to My Escalations as a local PEARL record.",
        "local_record_toast": (
            "{system} was added locally for {price} M ISK. "
            "PEARL did not buy anything in EVE and did not message the seller."
        ),
    },
    "pt-BR": {
        "history_state_ready": "Adquirir",
        "history_move_tooltip": "Adicionar {system} às Minhas Escalations como registro local do PEARL.",
        "local_record_toast": (
            "{system} foi adicionada localmente por {price} M ISK. "
            "O PEARL não comprou nada no EVE e não enviou mensagem ao vendedor."
        ),
    },
}

EN.update(_V038_TRANSLATIONS["en"])
for _language, _values in _V038_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V038_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V039_TRANSLATIONS = {
    "en": {
        "history_state_ready": "Acquire {system}",
        "history_state_in_progress": "{system} — In progress",
        "history_state_completed": "{system} — Completed",
        "history_state_failed": "{system} — Failed",
        "local_record_toast": (
            "Item moved to My Escalations — PEARL does not send messages to the seller!"
        ),
        "faction_group": "Escalation type / NPC faction",
        "faction_selector": "Faction profile:",
        "faction_enabled": "Monitor this faction/type",
        "faction_aliases": "Recognized names and abbreviations, one per line:",
        "allow_unknown_faction": "Accept offers whose faction is not recognized",
        "faction_angel": "Angel Cartel — ACNS",
        "faction_blood_raiders": "Blood Raiders — BRNS",
        "faction_guristas": "Guristas — The Maze",
        "faction_sansha": "Sansha — Centus Assembly",
        "faction_serpentis": "Serpentis — Fleet Shipyard",
        "faction_unknown": "unrecognized faction",
        "summary_factions": "Accepted factions: <b>{factions}</b><br>",
        "reason_faction_disabled": "The detected NPC faction is disabled",
        "reason_faction_unknown": "No accepted NPC faction was recognized",
    },
    "pt-BR": {
        "history_state_ready": "Adquirir {system}",
        "history_state_in_progress": "{system} — Em progresso",
        "history_state_completed": "{system} — Concluída",
        "history_state_failed": "{system} — Falhou",
        "local_record_toast": (
            "Item movido para Minhas Escalations — O PEARL não envia mensagens ao vendedor!"
        ),
        "faction_group": "Tipo de escalation / facção de NPCs",
        "faction_selector": "Perfil da facção:",
        "faction_enabled": "Monitorar esta facção/tipo",
        "faction_aliases": "Nomes e abreviações reconhecidos, um por linha:",
        "allow_unknown_faction": "Aceitar ofertas cuja facção não foi reconhecida",
        "faction_angel": "Angel Cartel — ACNS",
        "faction_blood_raiders": "Blood Raiders — BRNS",
        "faction_guristas": "Guristas — The Maze",
        "faction_sansha": "Sansha — Centus Assembly",
        "faction_serpentis": "Serpentis — Fleet Shipyard",
        "faction_unknown": "facção não reconhecida",
        "summary_factions": "Facções aceitas: <b>{factions}</b><br>",
        "reason_faction_disabled": "A facção de NPCs detectada está desativada",
        "reason_faction_unknown": "Nenhuma facção de NPCs aceita foi reconhecida",
    },
}

EN.update(_V039_TRANSLATIONS["en"])
for _language, _values in _V039_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V039_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V040_TRANSLATIONS = {
    "en": {
        "faction_selector": "Active faction for alerts:",
        "faction_enabled": "Monitor the selected faction/type",
        "allow_unknown_faction": (
            "Also accept offers with no recognized faction "
            "(never accepts another known faction)"
        ),
        "summary_factions": "Active faction filter: <b>{factions}</b><br>",
        "reason_faction_not_selected": "The detected NPC faction is not the selected faction",
        "complete_all_escalations": "Complete all",
        "remove_all_escalations": "Remove all",
        "complete_all_title": "Complete all escalations?",
        "complete_all_body": "Mark all {count} escalations as completed?",
        "remove_all_title": "Remove all escalations?",
        "remove_all_body": "Permanently remove all {count} items from My Escalations?",
    },
    "pt-BR": {
        "faction_selector": "Facção ativa para alertas:",
        "faction_enabled": "Monitorar a facção/tipo selecionado",
        "allow_unknown_faction": (
            "Também aceitar ofertas sem facção reconhecida "
            "(nunca aceita outra facção conhecida)"
        ),
        "summary_factions": "Filtro de facção ativo: <b>{factions}</b><br>",
        "reason_faction_not_selected": "A facção de NPCs detectada não é a facção selecionada",
        "complete_all_escalations": "Concluir todas",
        "remove_all_escalations": "Remover todas",
        "complete_all_title": "Concluir todas as escalations?",
        "complete_all_body": "Marcar todas as {count} escalations como concluídas?",
        "remove_all_title": "Remover todas as escalations?",
        "remove_all_body": "Remover permanentemente os {count} itens de Minhas Escalations?",
    },
}

EN.update(_V040_TRANSLATIONS["en"])
for _language, _values in _V040_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V040_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V041_TRANSLATIONS = {
    "en": {
        "progress_link_stargates": "Building stargate navigation graph...",
        "my_management_tab": "Escalations",
        "my_navigation_tab": "Navigation",
        "esi_group": "EVE SSO / characters",
        "esi_client_id": "Application Client ID:",
        "esi_callback": "Registered callback URL:",
        "esi_characters": "Authorized characters:",
        "esi_developer_portal": "EVE Developer Portal",
        "esi_add_character": "Add character",
        "esi_remove_character": "Remove selected",
        "esi_refresh_locations": "Refresh character locations",
        "esi_no_characters": "No authorized characters yet.",
        "esi_waiting_login": "Complete the EVE login in your browser and return to PEARL.",
        "esi_character_added": "{name} was authorized successfully.",
        "esi_login_failed": "EVE login failed: {error}",
        "esi_remove_title": "Remove ESI character?",
        "esi_remove_body": "Remove the local authorization for {name}?",
        "esi_configuration_required": "Enter the Client ID and authorize a character first.",
        "esi_refreshing_locations": "Refreshing character locations through ESI...",
        "esi_locations_updated": "Character locations updated.",
        "esi_locations_partial": "Some locations could not be updated: {errors}",
        "esi_setup_hint": (
            "Create a PKCE application in the EVE Developer Portal with the displayed callback "
            "and scopes esi-location.read_location.v1 + esi-ui.write_waypoint.v1. "
            "Then authorize each character separately."
        ),
        "location_not_refreshed": "location not refreshed",
        "navigation_group": "Escalation navigation and Black Ops jump planner",
        "navigation_target": "Target escalation:",
        "navigation_jump_origin": "Black Ops origin:",
        "navigation_manual_origin": "Manual origin system:",
        "navigation_manual": "Manual system",
        "navigation_jdc": "Jump Drive Calibration:",
        "navigation_destination_character": "Character receiving Set Destination:",
        "navigation_clear_route": "Replace that character's current route",
        "navigation_calculate": "Calculate gates and jumps",
        "navigation_set_destination": "Send Set Destination",
        "navigation_update_map": "Update navigation map",
        "navigation_busy": "Another navigation operation is still running.",
        "navigation_operation_failed": "Navigation operation failed: {error}",
        "navigation_map_required": (
            "Navigation data is missing. Use Update navigation map to download the current SDE."
        ),
        "navigation_map_updated": "Navigation map updated. Distances can now be calculated.",
        "navigation_origin_required": "Choose a character with a refreshed location or enter a manual origin.",
        "navigation_calculating": "Calculating gate distance and Black Ops route...",
        "navigation_calculated": "Navigation calculation completed.",
        "navigation_not_calculated": "Select an escalation and calculate its navigation data.",
        "navigation_unavailable": "No valid Black Ops route was found for this range.",
        "navigation_result": (
            "Cyno route from <b>{cyno_origin}</b>: <b>{jumps} gates</b> · "
            "Black Ops from <b>{jump_origin}</b>: <b>{light_years} LY direct</b> · "
            "JDC {jdc}, maximum leg <b>{maximum} LY</b>"
        ),
        "navigation_sending_destination": "Sending the destination to the selected EVE character...",
        "navigation_destination_sent": (
            "Set Destination sent to {character}: {system}. "
            "The command changes only that character's in-game route."
        ),
    },
    "pt-BR": {
        "progress_link_stargates": "Construindo o mapa de navegação por portais...",
        "my_management_tab": "Escalations",
        "my_navigation_tab": "Navegação",
        "esi_group": "EVE SSO / personagens",
        "esi_client_id": "Client ID do aplicativo:",
        "esi_callback": "Callback registrado:",
        "esi_characters": "Personagens autorizados:",
        "esi_developer_portal": "Portal de Desenvolvedores EVE",
        "esi_add_character": "Adicionar personagem",
        "esi_remove_character": "Remover selecionado",
        "esi_refresh_locations": "Atualizar locais dos personagens",
        "esi_no_characters": "Nenhum personagem autorizado ainda.",
        "esi_waiting_login": "Conclua o login do EVE no navegador e volte ao PEARL.",
        "esi_character_added": "{name} foi autorizado com sucesso.",
        "esi_login_failed": "Falha no login do EVE: {error}",
        "esi_remove_title": "Remover personagem ESI?",
        "esi_remove_body": "Remover a autorização local de {name}?",
        "esi_configuration_required": "Informe o Client ID e autorize um personagem primeiro.",
        "esi_refreshing_locations": "Atualizando os locais dos personagens pelo ESI...",
        "esi_locations_updated": "Locais dos personagens atualizados.",
        "esi_locations_partial": "Alguns locais não puderam ser atualizados: {errors}",
        "esi_setup_hint": (
            "Crie um aplicativo PKCE no Portal de Desenvolvedores EVE usando o callback exibido "
            "e as permissões esi-location.read_location.v1 + esi-ui.write_waypoint.v1. "
            "Autorize cada personagem separadamente."
        ),
        "location_not_refreshed": "local ainda não atualizado",
        "navigation_group": "Navegação das escalations e planejador de saltos Black Ops",
        "navigation_target": "Escalation de destino:",
        "navigation_jump_origin": "Origem dos Black Ops:",
        "navigation_manual_origin": "Sistema de origem manual:",
        "navigation_manual": "Sistema manual",
        "navigation_jdc": "Jump Drive Calibration:",
        "navigation_destination_character": "Personagem que receberá Set Destination:",
        "navigation_clear_route": "Substituir a rota atual desse personagem",
        "navigation_calculate": "Calcular portais e saltos",
        "navigation_set_destination": "Enviar Set Destination",
        "navigation_update_map": "Atualizar mapa de navegação",
        "navigation_busy": "Outra operação de navegação ainda está em andamento.",
        "navigation_operation_failed": "Falha na operação de navegação: {error}",
        "navigation_map_required": (
            "Faltam dados de navegação. Use Atualizar mapa de navegação para baixar o SDE atual."
        ),
        "navigation_map_updated": "Mapa de navegação atualizado. As distâncias já podem ser calculadas.",
        "navigation_origin_required": (
            "Escolha um personagem com local atualizado ou informe um sistema de origem manual."
        ),
        "navigation_calculating": "Calculando distância por portais e rota de Black Ops...",
        "navigation_calculated": "Cálculo de navegação concluído.",
        "navigation_not_calculated": "Selecione uma escalation e calcule seus dados de navegação.",
        "navigation_unavailable": "Nenhuma rota válida de Black Ops foi encontrada para esse alcance.",
        "navigation_result": (
            "Rota do cyno saindo de <b>{cyno_origin}</b>: <b>{jumps} pulos</b> · "
            "Black Ops saindo de <b>{jump_origin}</b>: <b>{light_years} LY diretos</b> · "
            "JDC {jdc}, trecho máximo <b>{maximum} LY</b>"
        ),
        "navigation_sending_destination": "Enviando o destino ao personagem selecionado no EVE...",
        "navigation_destination_sent": (
            "Set Destination enviado para {character}: {system}. "
            "O comando altera somente a rota desse personagem dentro do jogo."
        ),
    },
}

EN.update(_V041_TRANSLATIONS["en"])
for _language, _values in _V041_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V041_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V042_TRANSLATIONS = {
    "en": {
        "esi_group": "EVE SSO login and characters",
        "esi_login_explanation": "Connect or reconnect characters through EVE SSO.",
        "esi_add_character": "Connect EVE character",
        "esi_waiting_login": (
            "The official EVE login was opened in your browser. Choose a character "
            "and authorize PEARL."
        ),
        "esi_browser_failed": (
            "Windows could not open the browser. Check your default browser and try again."
        ),
        "esi_configuration_required": "Connect an EVE character first.",
        "esi_setup_hint": (
            "Use Connect EVE character. PEARL will open the official login automatically."
        ),
    },
    "pt-BR": {
        "esi_group": "Login EVE SSO e personagens",
        "esi_login_explanation": "Conecte ou reconecte personagens pelo EVE SSO.",
        "esi_add_character": "Conectar personagem EVE",
        "esi_waiting_login": (
            "O login oficial do EVE foi aberto no navegador. Escolha um personagem "
            "e autorize o PEARL."
        ),
        "esi_browser_failed": (
            "O Windows não conseguiu abrir o navegador. Verifique o navegador padrão "
            "e tente novamente."
        ),
        "esi_configuration_required": "Conecte primeiro um personagem do EVE.",
        "esi_setup_hint": (
            "Use Conectar personagem EVE. O PEARL abrirá o login oficial automaticamente."
        ),
    },
}

EN.update(_V042_TRANSLATIONS["en"])
for _language, _values in _V042_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V042_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V043_TRANSLATIONS = {
    "en": {
        "history_fuel": "Fuel estimate",
        "history_state_unavailable": "{system} — Unavailable",
        "history_mark_unavailable": "Mark {system} as unavailable",
        "history_unavailable_tooltip": (
            "{system} was marked unavailable, but you can still click to acquire it "
            "if a later agreement is made."
        ),
        "fuel_group": "Black Ops ship and conduit fuel",
        "fuel_ship": "Black Ops ship:",
        "fuel_jfc": "Jump Fuel Conservation:",
        "fuel_passengers": "Conduit passengers:",
        "fuel_note": (
            "One-way estimate. JFC reduces only the ship's own jump. Conduit fuel "
            "is fixed for the whole fleet and does not increase with passenger count. "
            "Maximum: 30 passengers."
        ),
        "fuel_not_calculated": "Calculate the route to estimate fuel and ISK.",
        "fuel_price_unavailable": "market price unavailable",
        "fuel_result": (
            "<b>{ship}</b> · {isotope} · ship jump: <b>{jump_units}</b> + "
            "conduit: <b>{conduit_units}</b> = <b>{total_units} units</b> · "
            "estimated cost: <b>{cost}</b> · {passengers} passenger(s)"
        ),
        "navigation_target_option": (
            "{system} — {remaining} — {jumps} — {light_years}"
        ),
        "navigation_target_remaining": "{remaining} remaining",
        "navigation_target_jumps": "{jumps} gates",
        "navigation_target_jumps_unknown": "gates not calculated",
    },
    "pt-BR": {
        "history_fuel": "Estimativa de combustível",
        "history_state_unavailable": "{system} — Indisponível",
        "history_mark_unavailable": "Marcar {system} como indisponível",
        "history_unavailable_tooltip": (
            "{system} foi marcada como indisponível, mas ainda pode ser adquirida "
            "caso exista um acordo posterior."
        ),
        "fuel_group": "Nave Black Ops e combustível do conduit",
        "fuel_ship": "Nave Black Ops:",
        "fuel_jfc": "Jump Fuel Conservation:",
        "fuel_passengers": "Passageiros no conduit:",
        "fuel_note": (
            "Estimativa somente de ida. JFC reduz apenas o salto da própria nave. O "
            "combustível do conduit é fixo para toda a frota e não aumenta com a "
            "quantidade de passageiros. Máximo: 30 passageiros."
        ),
        "fuel_not_calculated": "Calcule a rota para estimar combustível e ISK.",
        "fuel_price_unavailable": "preço de mercado indisponível",
        "fuel_result": (
            "<b>{ship}</b> · {isotope} · salto da nave: <b>{jump_units}</b> + "
            "conduit: <b>{conduit_units}</b> = <b>{total_units} unidades</b> · "
            "custo estimado: <b>{cost}</b> · {passengers} passageiro(s)"
        ),
        "navigation_target_option": (
            "{system} — {remaining} — {jumps} — {light_years}"
        ),
        "navigation_target_remaining": "{remaining} restantes",
        "navigation_target_jumps": "{jumps} pulos",
        "navigation_target_jumps_unknown": "pulos não calculados",
    },
}

EN.update(_V043_TRANSLATIONS["en"])
for _language, _values in _V043_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V043_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V044_TRANSLATIONS = {
    "en": {
        "donate_label": "Support PEARL:",
        "donate_button": "Donate to Plunder Skol",
        "universe_missing": "The navigation database will be downloaded automatically.",
        "esi_login_explanation": "Connect or reconnect characters through EVE SSO.",
        "fuel_use_conduit": "Use conduit (same cost for 1–30 ships)",
        "fuel_unit_price": "Isotope unit price (ISK):",
        "fuel_note": (
            "One-way estimate. JFC affects only the Black Ops jump. Each conduit "
            "activation costs a flat 1,000 isotopes, regardless of LY or fleet size."
        ),
        "fuel_result": (
            "<b>{ship}</b> · {isotope} · ship jump: <b>{jump_units}</b> + "
            "conduit: <b>{conduit_units}</b> = <b>{total_units} units</b> · "
            "estimated cost: <b>{cost}</b>"
        ),
        "invalid_duration_title": "Invalid remaining time",
        "invalid_duration_body": "Enter a duration such as 12h, 19hr or 23hrs.",
        "manual_duration_placeholder": "Enter time",
        "manual_duration_tooltip": "No time was detected for this system. Example: 12h",
        "navigation_recommend_route": "Recommend shortest escalation route",
        "navigation_send_all_waypoints": "Send all route waypoints",
        "navigation_map_required_auto": (
            "Navigation data is being prepared automatically. Try again when the download finishes."
        ),
        "navigation_map_updating_automatically": (
            "Updating the official map and routes automatically…"
        ),
        "navigation_map_auto_failed": "Automatic map update failed: {error}",
        "navigation_no_active_escalations": "There are no available/in-progress escalations to route.",
        "navigation_optimizing_route": "Finding the shortest route through active escalations…",
        "navigation_route_optimized": "Recommended route calculated. Fuel estimates were refreshed from the current Black Ops location.",
        "navigation_recommended_unavailable": "No route can reach every active escalation with the selected JDC level.",
        "navigation_recommended_summary": (
            "<b>{stops} escalation(s)</b> · <b>{jumps} Black Ops jumps</b> · "
            "{light_years} LY · <b>{fuel} {isotope}</b> · {cost}"
        ),
        "navigation_sending_waypoints": "Sending every cyno waypoint to the selected character…",
        "navigation_waypoints_sent": (
            "{count} waypoints sent to {character}. Final destination: {final}."
        ),
    },
    "pt-BR": {
        "donate_label": "Apoie o PEARL:",
        "donate_button": "Doar para Plunder Skol",
        "universe_missing": "O banco de navegação será baixado automaticamente.",
        "esi_login_explanation": "Conecte ou reconecte personagens pelo EVE SSO.",
        "fuel_use_conduit": "Usar conduit (mesmo custo para 1–30 naves)",
        "fuel_unit_price": "Preço da unidade do isótopo (ISK):",
        "fuel_note": (
            "Estimativa somente de ida. O JFC afeta apenas o salto da Black Ops. Cada "
            "ativação do conduit custa 1.000 isótopos fixos, sem depender dos LY ou da frota."
        ),
        "fuel_result": (
            "<b>{ship}</b> · {isotope} · salto da nave: <b>{jump_units}</b> + "
            "conduit: <b>{conduit_units}</b> = <b>{total_units} unidades</b> · "
            "custo estimado: <b>{cost}</b>"
        ),
        "invalid_duration_title": "Tempo restante inválido",
        "invalid_duration_body": "Informe uma duração como 12h, 19hr ou 23hrs.",
        "manual_duration_placeholder": "Informar tempo",
        "manual_duration_tooltip": "Nenhum tempo foi detectado para este sistema. Exemplo: 12h",
        "navigation_recommend_route": "Recomendar menor rota entre escalations",
        "navigation_send_all_waypoints": "Enviar todos os waypoints da rota",
        "navigation_map_required_auto": (
            "Os dados de navegação estão sendo preparados automaticamente. Tente novamente ao terminar."
        ),
        "navigation_map_updating_automatically": (
            "Atualizando automaticamente o mapa e as rotas oficiais…"
        ),
        "navigation_map_auto_failed": "A atualização automática do mapa falhou: {error}",
        "navigation_no_active_escalations": "Não há escalations disponíveis/em progresso para montar a rota.",
        "navigation_optimizing_route": "Calculando a menor rota entre as escalations ativas…",
        "navigation_route_optimized": "Rota recomendada calculada. As estimativas de combustível foram atualizadas a partir da localização atual da Black Ops.",
        "navigation_recommended_unavailable": "Não foi possível alcançar todas as escalations ativas com o JDC selecionado.",
        "navigation_recommended_summary": (
            "<b>{stops} escalation(s)</b> · <b>{jumps} saltos Black Ops</b> · "
            "{light_years} LY · <b>{fuel} {isotope}</b> · {cost}"
        ),
        "navigation_sending_waypoints": "Enviando cada waypoint de cyno ao personagem selecionado…",
        "navigation_waypoints_sent": (
            "{count} waypoints enviados para {character}. Destino final: {final}."
        ),
    },
}

EN.update(_V044_TRANSLATIONS["en"])
for _language, _values in _V044_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V044_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V045_TRANSLATIONS = {
    "en": {
        "buyer_characters_group": "Market purchase recognition",
        "buyer_characters_label": "Your buyer characters:",
        "buyer_characters_placeholder": "Plunder Skol; Alt Name",
        "buyer_characters_hint": (
            "Separate names with semicolons. When one of these characters replies "
            "with a system and x, that escalation moves directly to In progress."
        ),
        "history_state_outdated": "{system} — Outdated",
        "history_outdated_tooltip": (
            "{system} belongs to an older offer from this seller and was replaced "
            "by their latest message."
        ),
    },
    "pt-BR": {
        "buyer_characters_group": "Reconhecimento de compras no mercado",
        "buyer_characters_label": "Seus personagens compradores:",
        "buyer_characters_placeholder": "Plunder Skol; Nome do alt",
        "buyer_characters_hint": (
            "Separe os nomes com ponto e vírgula. Quando um destes personagens "
            "responder com o sistema e x, a escalation irá direto para Em progresso."
        ),
        "history_state_outdated": "{system} — Desatualizado",
        "history_outdated_tooltip": (
            "{system} pertence a uma oferta anterior deste vendedor e foi substituída "
            "pela mensagem mais recente dele."
        ),
    },
}

EN.update(_V045_TRANSLATIONS["en"])
for _language, _values in _V045_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V045_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V050_TRANSLATIONS = {
    "en": {
        "app_subtitle": "EVE escalations, routes, locals and multibox tools",
        "extra_placeholder": "JQP-7K\nWSK-1A\n3L3N-X\nWB-AYY\nZD1-Z2",
        "esi_top_button": "ESI characters",
        "esi_group": "EVE SSO characters",
        "esi_login_explanation": "Connect or reconnect characters through EVE SSO.",
        "esi_characters": "Character:",
        "esi_add_character": "Connect character",
        "esi_remove_character": "Remove character",
        "esi_no_characters": "No connected characters.",
        "esi_character_added": "{name} connected.",
        "esi_login_failed": "Connection failed: {error}",
        "esi_waiting_login": "Waiting for EVE SSO login…",
        "esi_browser_failed": "Could not open EVE SSO.",
        "esi_refreshing_locations": "Refreshing ESI locations…",
        "esi_locations_updated": "ESI locations updated.",
        "esi_locations_partial": "Some ESI connections failed: {errors}",
        "esi_status_connected": "ESI Connected",
        "esi_status_disconnected": "ESI Disconnected",
        "location_not_refreshed": "location unavailable",
        "history_fuel": "Fuel\nestimate / spent",
        "fuel_group": "Black Ops and conduit fuel",
        "fuel_ship": "Black Ops:",
        "fuel_jfc": "JFC:",
        "fuel_use_conduit": "Add conduit cost",
        "fuel_unit_price": "Isotope price:",
        "fuel_note": "Ship: 700 units/LY before JFC. Conduit: 1,000 units per jump.",
        "fuel_not_calculated": "Calculate a route to see fuel.",
        "fuel_price_unavailable": "price unavailable",
        "fuel_estimated_short": "Estimate",
        "fuel_spent_short": "Spent",
        "fuel_spent_summary": "Spent: {units} units · {cost}",
        "buyer_characters_group": "Your market characters",
        "buyer_characters_label": "Buyer names:",
        "buyer_characters_hint": "Separate character names with semicolons.",
        "history_state_outdated": "{system} — Outdated",
        "history_outdated_tooltip": "Replaced by this seller's latest offer.",
        "navigation_group": "Routes",
        "navigation_target": "Escalation:",
        "navigation_jump_origin": "Black Ops origin:",
        "navigation_manual_origin": "Manual origin:",
        "navigation_manual": "Manual",
        "navigation_jdc": "JDC:",
        "navigation_destination_character": "Cyno character:",
        "navigation_clear_route": "Clear previous route",
        "navigation_calculate": "Calculate route",
        "navigation_set_destination": "Set destination",
        "navigation_recommend_route": "Suggest escalation route",
        "navigation_send_all_waypoints": "Send route waypoints",
        "navigation_busy": "Another navigation task is running.",
        "navigation_calculating": "Calculating route…",
        "navigation_calculated": "Route calculated.",
        "navigation_optimizing_route": "Optimizing escalation route…",
        "navigation_route_optimized": "Suggested route ready.",
        "navigation_no_active_escalations": "No active escalations.",
        "navigation_origin_required": "Select a Black Ops origin.",
        "navigation_unavailable": "No valid route.",
    },
    "pt-BR": {
        "app_subtitle": "Escalations, rotas, locais e multibox do EVE",
        "extra_placeholder": "JQP-7K\nWSK-1A\n3L3N-X\nWB-AYY\nZD1-Z2",
        "esi_top_button": "Personagens ESI",
        "esi_group": "Personagens EVE SSO",
        "esi_login_explanation": "Conecte ou reconecte personagens pelo EVE SSO.",
        "esi_characters": "Personagem:",
        "esi_add_character": "Conectar personagem",
        "esi_remove_character": "Remover personagem",
        "esi_no_characters": "Nenhum personagem conectado.",
        "esi_character_added": "{name} conectado.",
        "esi_login_failed": "Falha na conexão: {error}",
        "esi_waiting_login": "Aguardando login no EVE SSO…",
        "esi_browser_failed": "Não foi possível abrir o EVE SSO.",
        "esi_refreshing_locations": "Atualizando locais pelo ESI…",
        "esi_locations_updated": "Locais ESI atualizados.",
        "esi_locations_partial": "Algumas conexões ESI falharam: {errors}",
        "esi_status_connected": "ESI Conectado",
        "esi_status_disconnected": "ESI Desconectado",
        "location_not_refreshed": "local indisponível",
        "history_fuel": "Combustível\nestimado / gasto",
        "fuel_group": "Combustível da Black Ops e conduit",
        "fuel_ship": "Black Ops:",
        "fuel_jfc": "JFC:",
        "fuel_use_conduit": "Adicionar custo do conduit",
        "fuel_unit_price": "Preço do isótopo:",
        "fuel_note": "Nave: 700 unidades/LY antes do JFC. Conduit: 1.000 por salto.",
        "fuel_not_calculated": "Calcule uma rota para ver o combustível.",
        "fuel_price_unavailable": "preço indisponível",
        "fuel_estimated_short": "Estimativa",
        "fuel_spent_short": "Gasto",
        "fuel_spent_summary": "Gasto: {units} unidades · {cost}",
        "buyer_characters_group": "Seus personagens do mercado",
        "buyer_characters_label": "Nomes dos compradores:",
        "buyer_characters_hint": "Separe os nomes dos personagens com ponto e vírgula.",
        "history_state_outdated": "{system} — Desatualizado",
        "history_outdated_tooltip": "Substituída pela oferta mais recente deste vendedor.",
        "navigation_group": "Rotas",
        "navigation_target": "Escalation:",
        "navigation_jump_origin": "Origem da Black Ops:",
        "navigation_manual_origin": "Origem manual:",
        "navigation_manual": "Manual",
        "navigation_jdc": "JDC:",
        "navigation_destination_character": "Personagem cyno:",
        "navigation_clear_route": "Limpar rota anterior",
        "navigation_calculate": "Calcular rota",
        "navigation_set_destination": "Definir destino",
        "navigation_recommend_route": "Sugerir rota entre escalations",
        "navigation_send_all_waypoints": "Enviar waypoints da rota",
        "navigation_busy": "Outra tarefa de navegação está em andamento.",
        "navigation_calculating": "Calculando rota…",
        "navigation_calculated": "Rota calculada.",
        "navigation_optimizing_route": "Otimizando rota das escalations…",
        "navigation_route_optimized": "Rota sugerida pronta.",
        "navigation_no_active_escalations": "Nenhuma escalation ativa.",
        "navigation_origin_required": "Selecione a origem da Black Ops.",
        "navigation_unavailable": "Nenhuma rota válida.",
    },
    "es": {
        "app_subtitle": "Escalations, rutas, ubicación y multibox de EVE",
        "extra_placeholder": "JQP-7K\nWSK-1A\n3L3N-X\nWB-AYY\nZD1-Z2",
        "esi_top_button": "Personajes ESI",
        "esi_group": "Personajes EVE SSO",
        "esi_login_explanation": "Conecta o reconecta personajes mediante EVE SSO.",
        "esi_characters": "Personaje:",
        "esi_add_character": "Conectar personaje",
        "esi_remove_character": "Eliminar personaje",
        "esi_no_characters": "No hay personajes conectados.",
        "esi_character_added": "{name} conectado.",
        "esi_login_failed": "Error de conexión: {error}",
        "esi_waiting_login": "Esperando el inicio de sesión de EVE SSO…",
        "esi_browser_failed": "No se pudo abrir EVE SSO.",
        "esi_refreshing_locations": "Actualizando ubicaciones ESI…",
        "esi_locations_updated": "Ubicaciones ESI actualizadas.",
        "esi_locations_partial": "Algunas conexiones ESI fallaron: {errors}",
        "esi_status_connected": "ESI conectado",
        "esi_status_disconnected": "ESI desconectado",
        "location_not_refreshed": "ubicación no disponible",
        "history_fuel": "Combustible\nestimado / gastado",
        "fuel_group": "Combustible de Black Ops y conduit",
        "fuel_ship": "Black Ops:", "fuel_jfc": "JFC:",
        "fuel_use_conduit": "Añadir coste del conduit",
        "fuel_unit_price": "Precio del isótopo:",
        "fuel_note": "Nave: 700 unidades/LY antes de JFC. Conduit: 1.000 por salto.",
        "fuel_not_calculated": "Calcula una ruta para ver el combustible.",
        "fuel_price_unavailable": "precio no disponible",
        "fuel_estimated_short": "Estimado", "fuel_spent_short": "Gastado",
        "fuel_spent_summary": "Gastado: {units} unidades · {cost}",
        "buyer_characters_group": "Tus personajes del mercado",
        "buyer_characters_label": "Compradores:",
        "buyer_characters_hint": "Separa los nombres con punto y coma.",
        "history_state_outdated": "{system} — Desactualizado",
        "history_outdated_tooltip": "Sustituida por la oferta más reciente del vendedor.",
        "navigation_group": "Rutas", "navigation_target": "Escalada:",
        "navigation_jump_origin": "Origen de Black Ops:",
        "navigation_manual_origin": "Origen manual:", "navigation_manual": "Manual",
        "navigation_jdc": "JDC:", "navigation_destination_character": "Personaje cyno:",
        "navigation_clear_route": "Borrar ruta anterior",
        "navigation_calculate": "Calcular ruta", "navigation_set_destination": "Fijar destino",
        "navigation_recommend_route": "Sugerir ruta de escaladas",
        "navigation_send_all_waypoints": "Enviar puntos de ruta",
        "navigation_busy": "Hay otra tarea de navegación activa.",
        "navigation_calculating": "Calculando ruta…", "navigation_calculated": "Ruta calculada.",
        "navigation_optimizing_route": "Optimizando ruta…",
        "navigation_route_optimized": "Ruta sugerida lista.",
        "navigation_no_active_escalations": "No hay escaladas activas.",
        "navigation_origin_required": "Selecciona el origen de Black Ops.",
        "navigation_unavailable": "No hay una ruta válida.",
    },
    "fr": {
        "app_subtitle": "Escalations, routes, positions et multibox EVE",
        "extra_placeholder": "JQP-7K\nWSK-1A\n3L3N-X\nWB-AYY\nZD1-Z2",
        "esi_top_button": "Personnages ESI", "esi_group": "Personnages EVE SSO",
        "esi_login_explanation": "Connectez ou reconnectez les personnages via EVE SSO.",
        "esi_characters": "Personnage :", "esi_add_character": "Connecter",
        "esi_remove_character": "Supprimer", "esi_no_characters": "Aucun personnage connecté.",
        "esi_character_added": "{name} connecté.", "esi_login_failed": "Échec de connexion : {error}",
        "esi_waiting_login": "Connexion EVE SSO en attente…", "esi_browser_failed": "Impossible d'ouvrir EVE SSO.",
        "esi_refreshing_locations": "Mise à jour des positions ESI…",
        "esi_locations_updated": "Positions ESI mises à jour.",
        "esi_locations_partial": "Certaines connexions ESI ont échoué : {errors}",
        "esi_status_connected": "ESI connecté", "esi_status_disconnected": "ESI déconnecté",
        "location_not_refreshed": "position indisponible",
        "history_fuel": "Carburant\nestimé / dépensé",
        "fuel_group": "Carburant Black Ops et conduit", "fuel_ship": "Black Ops :", "fuel_jfc": "JFC :",
        "fuel_use_conduit": "Ajouter le coût du conduit", "fuel_unit_price": "Prix de l'isotope :",
        "fuel_note": "Vaisseau : 700 unités/AL avant JFC. Conduit : 1 000 par saut.",
        "fuel_not_calculated": "Calculez une route pour voir le carburant.",
        "fuel_price_unavailable": "prix indisponible", "fuel_estimated_short": "Estimation",
        "fuel_spent_short": "Dépensé", "fuel_spent_summary": "Dépensé : {units} unités · {cost}",
        "buyer_characters_group": "Vos personnages du marché", "buyer_characters_label": "Acheteurs :",
        "buyer_characters_hint": "Séparez les noms par des points-virgules.",
        "history_state_outdated": "{system} — Obsolète",
        "history_outdated_tooltip": "Remplacée par l'offre la plus récente du vendeur.",
        "navigation_group": "Routes", "navigation_target": "Escalade :",
        "navigation_jump_origin": "Origine Black Ops :", "navigation_manual_origin": "Origine manuelle :",
        "navigation_manual": "Manuelle", "navigation_jdc": "JDC :",
        "navigation_destination_character": "Personnage cyno :", "navigation_clear_route": "Effacer l'ancienne route",
        "navigation_calculate": "Calculer la route", "navigation_set_destination": "Définir la destination",
        "navigation_recommend_route": "Suggérer une route", "navigation_send_all_waypoints": "Envoyer les points de route",
        "navigation_busy": "Une autre tâche de navigation est active.",
        "navigation_calculating": "Calcul de la route…", "navigation_calculated": "Route calculée.",
        "navigation_optimizing_route": "Optimisation de la route…", "navigation_route_optimized": "Route suggérée prête.",
        "navigation_no_active_escalations": "Aucune escalade active.",
        "navigation_origin_required": "Sélectionnez l'origine Black Ops.", "navigation_unavailable": "Aucune route valide.",
    },
    "de": {
        "app_subtitle": "EVE Escalations, Routen, Standorte und Multibox",
        "extra_placeholder": "JQP-7K\nWSK-1A\n3L3N-X\nWB-AYY\nZD1-Z2",
        "esi_top_button": "ESI-Charaktere", "esi_group": "EVE-SSO-Charaktere",
        "esi_login_explanation": "Charaktere über EVE SSO verbinden oder erneut anmelden.",
        "esi_characters": "Charakter:", "esi_add_character": "Charakter verbinden",
        "esi_remove_character": "Charakter entfernen", "esi_no_characters": "Keine verbundenen Charaktere.",
        "esi_character_added": "{name} verbunden.", "esi_login_failed": "Verbindung fehlgeschlagen: {error}",
        "esi_waiting_login": "Warte auf EVE-SSO-Anmeldung…", "esi_browser_failed": "EVE SSO konnte nicht geöffnet werden.",
        "esi_refreshing_locations": "ESI-Positionen werden aktualisiert…",
        "esi_locations_updated": "ESI-Positionen aktualisiert.",
        "esi_locations_partial": "Einige ESI-Verbindungen sind fehlgeschlagen: {errors}",
        "esi_status_connected": "ESI verbunden", "esi_status_disconnected": "ESI getrennt",
        "location_not_refreshed": "Position nicht verfügbar",
        "history_fuel": "Treibstoff\nSchätzung / Verbrauch",
        "fuel_group": "Black-Ops- und Conduit-Treibstoff", "fuel_ship": "Black Ops:", "fuel_jfc": "JFC:",
        "fuel_use_conduit": "Conduit-Kosten hinzufügen", "fuel_unit_price": "Isotopenpreis:",
        "fuel_note": "Schiff: 700 Einheiten/LY vor JFC. Conduit: 1.000 pro Sprung.",
        "fuel_not_calculated": "Route berechnen, um Treibstoff anzuzeigen.",
        "fuel_price_unavailable": "Preis nicht verfügbar", "fuel_estimated_short": "Schätzung",
        "fuel_spent_short": "Verbraucht", "fuel_spent_summary": "Verbraucht: {units} Einheiten · {cost}",
        "buyer_characters_group": "Eigene Marktcharaktere", "buyer_characters_label": "Käufer:",
        "buyer_characters_hint": "Namen mit Semikolon trennen.",
        "history_state_outdated": "{system} — Veraltet",
        "history_outdated_tooltip": "Durch das neueste Angebot dieses Verkäufers ersetzt.",
        "navigation_group": "Routen", "navigation_target": "Eskalation:",
        "navigation_jump_origin": "Black-Ops-Start:", "navigation_manual_origin": "Manueller Start:",
        "navigation_manual": "Manuell", "navigation_jdc": "JDC:",
        "navigation_destination_character": "Cyno-Charakter:", "navigation_clear_route": "Vorherige Route löschen",
        "navigation_calculate": "Route berechnen", "navigation_set_destination": "Ziel setzen",
        "navigation_recommend_route": "Eskalationsroute vorschlagen", "navigation_send_all_waypoints": "Routenpunkte senden",
        "navigation_busy": "Eine andere Navigationsaufgabe läuft.",
        "navigation_calculating": "Route wird berechnet…", "navigation_calculated": "Route berechnet.",
        "navigation_optimizing_route": "Route wird optimiert…", "navigation_route_optimized": "Vorgeschlagene Route bereit.",
        "navigation_no_active_escalations": "Keine aktiven Eskalationen.",
        "navigation_origin_required": "Black-Ops-Start auswählen.", "navigation_unavailable": "Keine gültige Route.",
    },
    "it": {
        "app_subtitle": "Escalation, rotte, posizioni e multibox EVE",
        "extra_placeholder": "JQP-7K\nWSK-1A\n3L3N-X\nWB-AYY\nZD1-Z2",
        "esi_top_button": "Personaggi ESI", "esi_group": "Personaggi EVE SSO",
        "esi_login_explanation": "Connetti o riconnetti i personaggi tramite EVE SSO.",
        "esi_characters": "Personaggio:", "esi_add_character": "Connetti personaggio",
        "esi_remove_character": "Rimuovi personaggio", "esi_no_characters": "Nessun personaggio connesso.",
        "esi_character_added": "{name} connesso.", "esi_login_failed": "Connessione fallita: {error}",
        "esi_waiting_login": "In attesa del login EVE SSO…", "esi_browser_failed": "Impossibile aprire EVE SSO.",
        "esi_refreshing_locations": "Aggiornamento posizioni ESI…", "esi_locations_updated": "Posizioni ESI aggiornate.",
        "esi_locations_partial": "Alcune connessioni ESI non sono riuscite: {errors}",
        "esi_status_connected": "ESI connesso", "esi_status_disconnected": "ESI disconnesso",
        "location_not_refreshed": "posizione non disponibile",
        "history_fuel": "Carburante\nstimato / usato", "fuel_group": "Carburante Black Ops e conduit",
        "fuel_ship": "Black Ops:", "fuel_jfc": "JFC:", "fuel_use_conduit": "Aggiungi costo conduit",
        "fuel_unit_price": "Prezzo isotopo:", "fuel_note": "Nave: 700 unità/LY prima di JFC. Conduit: 1.000 per salto.",
        "fuel_not_calculated": "Calcola una rotta per vedere il carburante.",
        "fuel_price_unavailable": "prezzo non disponibile", "fuel_estimated_short": "Stima",
        "fuel_spent_short": "Usato", "fuel_spent_summary": "Usato: {units} unità · {cost}",
        "buyer_characters_group": "I tuoi personaggi di mercato", "buyer_characters_label": "Acquirenti:",
        "buyer_characters_hint": "Separa i nomi con punto e virgola.",
        "history_state_outdated": "{system} — Obsoleta", "history_outdated_tooltip": "Sostituita dall'offerta più recente del venditore.",
        "navigation_group": "Rotte", "navigation_target": "Escalation:", "navigation_jump_origin": "Origine Black Ops:",
        "navigation_manual_origin": "Origine manuale:", "navigation_manual": "Manuale", "navigation_jdc": "JDC:",
        "navigation_destination_character": "Personaggio cyno:", "navigation_clear_route": "Cancella rotta precedente",
        "navigation_calculate": "Calcola rotta", "navigation_set_destination": "Imposta destinazione",
        "navigation_recommend_route": "Suggerisci rotta escalation", "navigation_send_all_waypoints": "Invia waypoint rotta",
        "navigation_busy": "È attiva un'altra operazione di navigazione.",
        "navigation_calculating": "Calcolo rotta…", "navigation_calculated": "Rotta calcolata.",
        "navigation_optimizing_route": "Ottimizzazione rotta…", "navigation_route_optimized": "Rotta suggerita pronta.",
        "navigation_no_active_escalations": "Nessuna escalation attiva.",
        "navigation_origin_required": "Seleziona l'origine Black Ops.", "navigation_unavailable": "Nessuna rotta valida.",
    },
    "ru": {
        "app_subtitle": "Эскалации, маршруты, позиции и multibox EVE",
        "extra_placeholder": "JQP-7K\nWSK-1A\n3L3N-X\nWB-AYY\nZD1-Z2",
        "esi_top_button": "Персонажи ESI", "esi_group": "Персонажи EVE SSO",
        "esi_login_explanation": "Подключите или переподключите персонажей через EVE SSO.",
        "esi_characters": "Персонаж:", "esi_add_character": "Подключить персонажа",
        "esi_remove_character": "Удалить персонажа", "esi_no_characters": "Нет подключённых персонажей.",
        "esi_character_added": "{name} подключён.", "esi_login_failed": "Ошибка подключения: {error}",
        "esi_waiting_login": "Ожидание входа EVE SSO…", "esi_browser_failed": "Не удалось открыть EVE SSO.",
        "esi_refreshing_locations": "Обновление местоположений ESI…", "esi_locations_updated": "Местоположения ESI обновлены.",
        "esi_locations_partial": "Некоторые подключения ESI не работают: {errors}",
        "esi_status_connected": "ESI подключён", "esi_status_disconnected": "ESI отключён",
        "location_not_refreshed": "местоположение недоступно",
        "history_fuel": "Топливо\nоценка / расход", "fuel_group": "Топливо Black Ops и conduit",
        "fuel_ship": "Black Ops:", "fuel_jfc": "JFC:", "fuel_use_conduit": "Добавить расход conduit",
        "fuel_unit_price": "Цена изотопа:", "fuel_note": "Корабль: 700 ед./LY до JFC. Conduit: 1 000 за прыжок.",
        "fuel_not_calculated": "Рассчитайте маршрут для оценки топлива.",
        "fuel_price_unavailable": "цена недоступна", "fuel_estimated_short": "Оценка",
        "fuel_spent_short": "Потрачено", "fuel_spent_summary": "Потрачено: {units} ед. · {cost}",
        "buyer_characters_group": "Ваши торговые персонажи", "buyer_characters_label": "Покупатели:",
        "buyer_characters_hint": "Разделяйте имена точкой с запятой.",
        "history_state_outdated": "{system} — Устарело", "history_outdated_tooltip": "Заменено новым предложением продавца.",
        "navigation_group": "Маршруты", "navigation_target": "Экспедиция:", "navigation_jump_origin": "Старт Black Ops:",
        "navigation_manual_origin": "Ручной старт:", "navigation_manual": "Вручную", "navigation_jdc": "JDC:",
        "navigation_destination_character": "Cyno-персонаж:", "navigation_clear_route": "Очистить старый маршрут",
        "navigation_calculate": "Рассчитать маршрут", "navigation_set_destination": "Задать пункт назначения",
        "navigation_recommend_route": "Предложить маршрут", "navigation_send_all_waypoints": "Отправить точки маршрута",
        "navigation_busy": "Выполняется другая задача навигации.",
        "navigation_calculating": "Расчёт маршрута…", "navigation_calculated": "Маршрут рассчитан.",
        "navigation_optimizing_route": "Оптимизация маршрута…", "navigation_route_optimized": "Предложенный маршрут готов.",
        "navigation_no_active_escalations": "Нет активных экспедиций.",
        "navigation_origin_required": "Выберите старт Black Ops.", "navigation_unavailable": "Допустимый маршрут не найден.",
    },
    "zh-CN": {
        "app_subtitle": "EVE 远征、路线、位置与多开工具",
        "extra_placeholder": "JQP-7K\nWSK-1A\n3L3N-X\nWB-AYY\nZD1-Z2",
        "esi_top_button": "ESI 角色", "esi_group": "EVE SSO 角色",
        "esi_login_explanation": "通过 EVE SSO 连接或重新连接角色。",
        "esi_characters": "角色：", "esi_add_character": "连接角色", "esi_remove_character": "移除角色",
        "esi_no_characters": "没有已连接角色。", "esi_character_added": "{name} 已连接。",
        "esi_login_failed": "连接失败：{error}", "esi_waiting_login": "正在等待 EVE SSO 登录…",
        "esi_browser_failed": "无法打开 EVE SSO。", "esi_refreshing_locations": "正在更新 ESI 位置…",
        "esi_locations_updated": "ESI 位置已更新。", "esi_locations_partial": "部分 ESI 连接失败：{errors}",
        "esi_status_connected": "ESI 已连接", "esi_status_disconnected": "ESI 未连接",
        "location_not_refreshed": "位置不可用",
        "history_fuel": "燃料\n预计 / 已用", "fuel_group": "Black Ops 与 conduit 燃料",
        "fuel_ship": "Black Ops：", "fuel_jfc": "JFC：", "fuel_use_conduit": "加入 conduit 消耗",
        "fuel_unit_price": "同位素价格：", "fuel_note": "舰船：JFC 前每 LY 700 单位。Conduit：每跳 1,000 单位。",
        "fuel_not_calculated": "计算路线后显示燃料。", "fuel_price_unavailable": "价格不可用",
        "fuel_estimated_short": "预计", "fuel_spent_short": "已用", "fuel_spent_summary": "已用：{units} 单位 · {cost}",
        "buyer_characters_group": "你的市场角色", "buyer_characters_label": "买家角色：",
        "buyer_characters_hint": "角色名之间使用分号。", "history_state_outdated": "{system} — 已过期",
        "history_outdated_tooltip": "已被该卖家的最新报价替换。",
        "navigation_group": "路线", "navigation_target": "远征：", "navigation_jump_origin": "Black Ops 起点：",
        "navigation_manual_origin": "手动起点：", "navigation_manual": "手动", "navigation_jdc": "JDC：",
        "navigation_destination_character": "诱导角色：", "navigation_clear_route": "清除旧路线",
        "navigation_calculate": "计算路线", "navigation_set_destination": "设置目的地",
        "navigation_recommend_route": "推荐远征路线", "navigation_send_all_waypoints": "发送路线航点",
        "navigation_busy": "另一项导航任务正在运行。", "navigation_calculating": "正在计算路线…",
        "navigation_calculated": "路线已计算。", "navigation_optimizing_route": "正在优化路线…",
        "navigation_route_optimized": "推荐路线已就绪。", "navigation_no_active_escalations": "没有进行中的远征。",
        "navigation_origin_required": "请选择 Black Ops 起点。", "navigation_unavailable": "没有有效路线。",
    },
}

EN.update(_V050_TRANSLATIONS["en"])
for _language, _values in _V050_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)


_V050_STATUS_TRANSLATIONS = {
    "en": {
        "esi_remove_title": "Remove ESI character?", "esi_remove_body": "Remove {name}?",
        "navigation_operation_failed": "Navigation failed: {error}",
        "navigation_map_required_auto": "Navigation data is still updating.",
        "navigation_map_updating_automatically": "Updating navigation data…",
        "navigation_map_auto_failed": "Map update failed: {error}",
        "navigation_not_calculated": "Route not calculated.",
        "navigation_result": "Cyno: <b>{cyno_origin}</b> · {jumps} gates | Black Ops: <b>{jump_origin}</b> · {light_years} LY | JDC {jdc} · max {maximum} LY",
        "navigation_sending_destination": "Sending destination…",
        "navigation_destination_sent": "Destination {system} sent to {character}.",
        "navigation_recommended_unavailable": "No route reaches every active escalation.",
        "navigation_recommended_summary": "<b>{stops} stops</b> · <b>{jumps} jumps</b> · {light_years} LY · <b>{fuel} {isotope}</b> · {cost}",
        "navigation_sending_waypoints": "Sending route waypoints…",
        "navigation_waypoints_sent": "{count} waypoints sent to {character}. Final: {final}.",
        "navigation_target_remaining": "{remaining} left", "navigation_target_jumps": "{jumps} gates",
        "navigation_target_jumps_unknown": "gates pending",
        "history_state_unavailable": "{system} — Unavailable", "history_mark_unavailable": "Mark {system} unavailable",
        "buyer_characters_placeholder": "Plunder Skol; Alt Name",
    },
    "pt-BR": {
        "esi_remove_title": "Remover personagem ESI?", "esi_remove_body": "Remover {name}?",
        "navigation_operation_failed": "Falha na navegação: {error}",
        "navigation_map_required_auto": "Os dados de navegação ainda estão atualizando.",
        "navigation_map_updating_automatically": "Atualizando dados de navegação…",
        "navigation_map_auto_failed": "Falha ao atualizar o mapa: {error}",
        "navigation_not_calculated": "Rota não calculada.",
        "navigation_result": "Cyno: <b>{cyno_origin}</b> · {jumps} gates | Black Ops: <b>{jump_origin}</b> · {light_years} LY | JDC {jdc} · máx. {maximum} LY",
        "navigation_sending_destination": "Enviando destino…",
        "navigation_destination_sent": "Destino {system} enviado para {character}.",
        "navigation_recommended_unavailable": "Nenhuma rota alcança todas as escalations ativas.",
        "navigation_recommended_summary": "<b>{stops} paradas</b> · <b>{jumps} saltos</b> · {light_years} LY · <b>{fuel} {isotope}</b> · {cost}",
        "navigation_sending_waypoints": "Enviando waypoints da rota…",
        "navigation_waypoints_sent": "{count} waypoints enviados para {character}. Final: {final}.",
        "navigation_target_remaining": "restam {remaining}", "navigation_target_jumps": "{jumps} gates",
        "navigation_target_jumps_unknown": "gates pendentes",
        "history_state_unavailable": "{system} — Indisponível", "history_mark_unavailable": "Marcar {system} indisponível",
        "buyer_characters_placeholder": "Plunder Skol; Nome do alt",
    },
    "es": {
        "esi_remove_title": "¿Eliminar personaje ESI?", "esi_remove_body": "¿Eliminar a {name}?",
        "navigation_operation_failed": "Error de navegación: {error}", "navigation_map_required_auto": "Los datos de navegación se están actualizando.",
        "navigation_map_updating_automatically": "Actualizando datos de navegación…", "navigation_map_auto_failed": "Error al actualizar el mapa: {error}",
        "navigation_not_calculated": "Ruta no calculada.",
        "navigation_result": "Cyno: <b>{cyno_origin}</b> · {jumps} puertas | Black Ops: <b>{jump_origin}</b> · {light_years} LY | JDC {jdc} · máx. {maximum} LY",
        "navigation_sending_destination": "Enviando destino…", "navigation_destination_sent": "Destino {system} enviado a {character}.",
        "navigation_recommended_unavailable": "Ninguna ruta alcanza todas las escaladas activas.",
        "navigation_recommended_summary": "<b>{stops} paradas</b> · <b>{jumps} saltos</b> · {light_years} LY · <b>{fuel} {isotope}</b> · {cost}",
        "navigation_sending_waypoints": "Enviando puntos de ruta…", "navigation_waypoints_sent": "{count} puntos enviados a {character}. Final: {final}.",
        "navigation_target_remaining": "quedan {remaining}", "navigation_target_jumps": "{jumps} puertas", "navigation_target_jumps_unknown": "puertas pendientes",
        "history_state_unavailable": "{system} — No disponible", "history_mark_unavailable": "Marcar {system} no disponible",
        "buyer_characters_placeholder": "Plunder Skol; Nombre del alt",
    },
    "fr": {
        "esi_remove_title": "Supprimer le personnage ESI ?", "esi_remove_body": "Supprimer {name} ?",
        "navigation_operation_failed": "Échec de navigation : {error}", "navigation_map_required_auto": "Les données de navigation sont en cours de mise à jour.",
        "navigation_map_updating_automatically": "Mise à jour des données de navigation…", "navigation_map_auto_failed": "Échec de mise à jour : {error}",
        "navigation_not_calculated": "Route non calculée.",
        "navigation_result": "Cyno : <b>{cyno_origin}</b> · {jumps} portes | Black Ops : <b>{jump_origin}</b> · {light_years} AL | JDC {jdc} · max. {maximum} AL",
        "navigation_sending_destination": "Envoi de la destination…", "navigation_destination_sent": "Destination {system} envoyée à {character}.",
        "navigation_recommended_unavailable": "Aucune route n'atteint toutes les escalades actives.",
        "navigation_recommended_summary": "<b>{stops} arrêts</b> · <b>{jumps} sauts</b> · {light_years} AL · <b>{fuel} {isotope}</b> · {cost}",
        "navigation_sending_waypoints": "Envoi des points de route…", "navigation_waypoints_sent": "{count} points envoyés à {character}. Fin : {final}.",
        "navigation_target_remaining": "reste {remaining}", "navigation_target_jumps": "{jumps} portes", "navigation_target_jumps_unknown": "portes en attente",
        "history_state_unavailable": "{system} — Indisponible", "history_mark_unavailable": "Marquer {system} indisponible",
        "buyer_characters_placeholder": "Plunder Skol; Nom de l'alt",
    },
    "de": {
        "esi_remove_title": "ESI-Charakter entfernen?", "esi_remove_body": "{name} entfernen?",
        "navigation_operation_failed": "Navigation fehlgeschlagen: {error}", "navigation_map_required_auto": "Navigationsdaten werden noch aktualisiert.",
        "navigation_map_updating_automatically": "Navigationsdaten werden aktualisiert…", "navigation_map_auto_failed": "Kartenupdate fehlgeschlagen: {error}",
        "navigation_not_calculated": "Route nicht berechnet.",
        "navigation_result": "Cyno: <b>{cyno_origin}</b> · {jumps} Tore | Black Ops: <b>{jump_origin}</b> · {light_years} LY | JDC {jdc} · max. {maximum} LY",
        "navigation_sending_destination": "Ziel wird gesendet…", "navigation_destination_sent": "Ziel {system} an {character} gesendet.",
        "navigation_recommended_unavailable": "Keine Route erreicht alle aktiven Eskalationen.",
        "navigation_recommended_summary": "<b>{stops} Stopps</b> · <b>{jumps} Sprünge</b> · {light_years} LY · <b>{fuel} {isotope}</b> · {cost}",
        "navigation_sending_waypoints": "Routenpunkte werden gesendet…", "navigation_waypoints_sent": "{count} Punkte an {character} gesendet. Ziel: {final}.",
        "navigation_target_remaining": "noch {remaining}", "navigation_target_jumps": "{jumps} Tore", "navigation_target_jumps_unknown": "Tore ausstehend",
        "history_state_unavailable": "{system} — Nicht verfügbar", "history_mark_unavailable": "{system} nicht verfügbar markieren",
        "buyer_characters_placeholder": "Plunder Skol; Alt-Name",
    },
    "it": {
        "esi_remove_title": "Rimuovere il personaggio ESI?", "esi_remove_body": "Rimuovere {name}?",
        "navigation_operation_failed": "Navigazione fallita: {error}", "navigation_map_required_auto": "I dati di navigazione sono in aggiornamento.",
        "navigation_map_updating_automatically": "Aggiornamento dati di navigazione…", "navigation_map_auto_failed": "Aggiornamento mappa fallito: {error}",
        "navigation_not_calculated": "Rotta non calcolata.",
        "navigation_result": "Cyno: <b>{cyno_origin}</b> · {jumps} gate | Black Ops: <b>{jump_origin}</b> · {light_years} LY | JDC {jdc} · max {maximum} LY",
        "navigation_sending_destination": "Invio destinazione…", "navigation_destination_sent": "Destinazione {system} inviata a {character}.",
        "navigation_recommended_unavailable": "Nessuna rotta raggiunge tutte le escalation attive.",
        "navigation_recommended_summary": "<b>{stops} tappe</b> · <b>{jumps} salti</b> · {light_years} LY · <b>{fuel} {isotope}</b> · {cost}",
        "navigation_sending_waypoints": "Invio waypoint…", "navigation_waypoints_sent": "{count} waypoint inviati a {character}. Finale: {final}.",
        "navigation_target_remaining": "restano {remaining}", "navigation_target_jumps": "{jumps} gate", "navigation_target_jumps_unknown": "gate in attesa",
        "history_state_unavailable": "{system} — Non disponibile", "history_mark_unavailable": "Segna {system} non disponibile",
        "buyer_characters_placeholder": "Plunder Skol; Nome alt",
    },
    "ru": {
        "esi_remove_title": "Удалить персонажа ESI?", "esi_remove_body": "Удалить {name}?",
        "navigation_operation_failed": "Ошибка навигации: {error}", "navigation_map_required_auto": "Данные навигации ещё обновляются.",
        "navigation_map_updating_automatically": "Обновление данных навигации…", "navigation_map_auto_failed": "Ошибка обновления карты: {error}",
        "navigation_not_calculated": "Маршрут не рассчитан.",
        "navigation_result": "Cyno: <b>{cyno_origin}</b> · {jumps} ворот | Black Ops: <b>{jump_origin}</b> · {light_years} LY | JDC {jdc} · макс. {maximum} LY",
        "navigation_sending_destination": "Отправка пункта назначения…", "navigation_destination_sent": "Пункт {system} отправлен персонажу {character}.",
        "navigation_recommended_unavailable": "Нет маршрута ко всем активным экспедициям.",
        "navigation_recommended_summary": "<b>{stops} точек</b> · <b>{jumps} прыжков</b> · {light_years} LY · <b>{fuel} {isotope}</b> · {cost}",
        "navigation_sending_waypoints": "Отправка точек маршрута…", "navigation_waypoints_sent": "{count} точек отправлено персонажу {character}. Финиш: {final}.",
        "navigation_target_remaining": "осталось {remaining}", "navigation_target_jumps": "{jumps} ворот", "navigation_target_jumps_unknown": "ворота не рассчитаны",
        "history_state_unavailable": "{system} — Недоступно", "history_mark_unavailable": "Отметить {system} недоступным",
        "buyer_characters_placeholder": "Plunder Skol; Имя альта",
    },
    "zh-CN": {
        "esi_remove_title": "移除 ESI 角色？", "esi_remove_body": "移除 {name}？",
        "navigation_operation_failed": "导航失败：{error}", "navigation_map_required_auto": "导航数据仍在更新。",
        "navigation_map_updating_automatically": "正在更新导航数据…", "navigation_map_auto_failed": "地图更新失败：{error}",
        "navigation_not_calculated": "路线尚未计算。",
        "navigation_result": "诱导：<b>{cyno_origin}</b> · {jumps} 星门 | Black Ops：<b>{jump_origin}</b> · {light_years} LY | JDC {jdc} · 最大 {maximum} LY",
        "navigation_sending_destination": "正在发送目的地…", "navigation_destination_sent": "已将 {system} 发送给 {character}。",
        "navigation_recommended_unavailable": "没有路线可以到达所有进行中的远征。",
        "navigation_recommended_summary": "<b>{stops} 个停靠点</b> · <b>{jumps} 次跳跃</b> · {light_years} LY · <b>{fuel} {isotope}</b> · {cost}",
        "navigation_sending_waypoints": "正在发送路线航点…", "navigation_waypoints_sent": "已向 {character} 发送 {count} 个航点。终点：{final}。",
        "navigation_target_remaining": "剩余 {remaining}", "navigation_target_jumps": "{jumps} 星门", "navigation_target_jumps_unknown": "星门数待计算",
        "history_state_unavailable": "{system} — 不可用", "history_mark_unavailable": "将 {system} 标记为不可用",
        "buyer_characters_placeholder": "Plunder Skol; 小号名称",
    },
}

EN.update(_V050_STATUS_TRANSLATIONS["en"])
for _language, _values in _V050_STATUS_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)


_V050_FUEL_RESULT = {
    "en": "<b>{ship}</b> · {isotope} · ship: <b>{jump_units}</b> + conduit: <b>{conduit_units}</b> = <b>{total_units}</b> · {cost}",
    "pt-BR": "<b>{ship}</b> · {isotope} · nave: <b>{jump_units}</b> + conduit: <b>{conduit_units}</b> = <b>{total_units}</b> · {cost}",
    "es": "<b>{ship}</b> · {isotope} · nave: <b>{jump_units}</b> + conduit: <b>{conduit_units}</b> = <b>{total_units}</b> · {cost}",
    "fr": "<b>{ship}</b> · {isotope} · vaisseau : <b>{jump_units}</b> + conduit : <b>{conduit_units}</b> = <b>{total_units}</b> · {cost}",
    "de": "<b>{ship}</b> · {isotope} · Schiff: <b>{jump_units}</b> + Conduit: <b>{conduit_units}</b> = <b>{total_units}</b> · {cost}",
    "it": "<b>{ship}</b> · {isotope} · nave: <b>{jump_units}</b> + conduit: <b>{conduit_units}</b> = <b>{total_units}</b> · {cost}",
    "ru": "<b>{ship}</b> · {isotope} · корабль: <b>{jump_units}</b> + conduit: <b>{conduit_units}</b> = <b>{total_units}</b> · {cost}",
    "zh-CN": "<b>{ship}</b> · {isotope} · 舰船：<b>{jump_units}</b> + conduit：<b>{conduit_units}</b> = <b>{total_units}</b> · {cost}",
}
EN["fuel_result"] = _V050_FUEL_RESULT["en"]
for _language, _value in _V050_FUEL_RESULT.items():
    TRANSLATIONS[_language]["fuel_result"] = _value


# Older screens gained several English-only labels while navigation and
# escalation management evolved. Keep every visible language self-contained.
_V050_INTERFACE_TRANSLATIONS = {
    "en": {
        "confirm_move_detected_price": "Detected price for {system}: {price} M ISK. Add it to My Escalations?",
        "history_unavailable_tooltip": "{system} is unavailable. It can still be acquired after a later agreement.",
    },
    "pt-BR": {
        "confirm_move_detected_price": "Preço identificado para {system}: {price} M ISK. Adicionar a Minhas Escalations?",
        "history_unavailable_tooltip": "{system} está indisponível. Ainda pode ser adquirida após um novo acordo.",
    },
    "es": {
        "start_monitoring_attention": "HAZ CLIC AQUÍ PARA INICIAR EL MONITOREO", "play": "Reproducir",
        "show_private_channels": "Mostrar chats privados detectados", "clear_private_channels": "Borrar chats privados guardados",
        "private_channels_cleared": "Se eliminaron {count} chats privados de la lista.",
        "show_special_regions": "Mostrar regiones especiales, de agujeros de gusano y no disponibles",
        "history_offer": "Resumen de oferta", "tab_my_escalations": "Mis escaladas", "advanced_data_title": "Opciones avanzadas de datos del universo",
        "history_actions": "Acciones", "buy_system": "Comprar {system}", "purchase_settings": "Datos de compra",
        "my_status": "Estado", "my_status_purchased": "Comprada", "my_status_completed": "Completada", "my_status_failed": "Fallida",
        "my_seller": "Vendedor", "my_purchased_at": "Comprada el", "my_profit": "Beneficio", "remove": "Eliminar",
        "remove_escalation_title": "Eliminar escalada", "remove_escalation_body": "¿Eliminar esta escalada del registro?",
        "profit_summary": "{count} escaladas | Invertido: {paid} M ISK | Botín: {loot} M ISK | Beneficio: {profit} M ISK",
        "move_system": "Mover {system}", "invalid_money_title": "Importe no válido",
        "invalid_money_body": "Introduce un número; los decimales pueden usar coma o punto.",
        "confirm_move_detected_price": "Precio detectado para {system}: {price} M ISK. ¿Añadirla a Mis escaladas?",
        "my_remaining": "Tiempo restante", "my_expires_at": "Expiración aprox.", "timer_expired": "Expirada",
        "investment_label": "INVERSIÓN", "loot_label": "BOTÍN", "profit_label": "BENEFICIO",
        "faction_group": "Tipo de escalada / facción NPC", "faction_aliases": "Nombres y abreviaturas reconocidos, uno por línea:",
        "faction_unknown": "facción no reconocida", "reason_faction_disabled": "La facción NPC detectada está desactivada",
        "reason_faction_unknown": "No se reconoció una facción NPC aceptada", "reason_faction_not_selected": "La facción NPC detectada no es la seleccionada",
        "complete_all_escalations": "Completar todas", "remove_all_escalations": "Eliminar todas",
        "complete_all_title": "¿Completar todas las escaladas?", "complete_all_body": "¿Marcar las {count} escaladas como completadas?",
        "remove_all_title": "¿Eliminar todas las escaladas?", "remove_all_body": "¿Eliminar permanentemente los {count} elementos?",
        "progress_link_stargates": "Creando red de navegación por puertas…", "my_management_tab": "Escaladas", "my_navigation_tab": "Navegación",
        "esi_client_id": "ID de cliente de la aplicación:", "esi_callback": "URL de retorno registrada:", "esi_developer_portal": "Portal de desarrolladores de EVE",
        "esi_refresh_locations": "Actualizar ubicaciones", "navigation_update_map": "Actualizar mapa de navegación",
        "navigation_map_required": "Faltan datos de navegación. Actualiza el mapa para descargar el SDE actual.",
        "navigation_map_updated": "Mapa actualizado. Ya se pueden calcular distancias.",
        "history_unavailable_tooltip": "{system} no está disponible. Aún puede adquirirse tras otro acuerdo.",
        "fuel_passengers": "Pasajeros del conduit:", "navigation_target_option": "{system} — {remaining} — {jumps} — {light_years}",
        "invalid_duration_title": "Tiempo restante no válido", "invalid_duration_body": "Introduce una duración como 12h, 19hr o 23hrs.",
        "manual_duration_placeholder": "Introduce el tiempo", "manual_duration_tooltip": "No se detectó tiempo para este sistema. Ejemplo: 12h",
    },
    "fr": {
        "history_message": "Message", "start_monitoring_attention": "CLIQUEZ ICI POUR DÉMARRER LA SURVEILLANCE", "play": "Lire",
        "show_private_channels": "Afficher les chats privés détectés", "clear_private_channels": "Effacer les chats privés enregistrés",
        "private_channels_cleared": "{count} chats privés supprimés de la liste.",
        "show_special_regions": "Afficher les régions spéciales, de trous de ver et indisponibles",
        "history_offer": "Résumé de l'offre", "tab_my_escalations": "Mes escalades", "advanced_data_title": "Options avancées des données de l'univers",
        "history_actions": "Actions", "buy_system": "Acheter {system}", "purchase_settings": "Paramètres d'achat",
        "my_status": "Statut", "my_status_purchased": "Achetée", "my_status_completed": "Terminée", "my_status_failed": "Échouée",
        "my_seller": "Vendeur", "my_purchased_at": "Achetée le", "my_profit": "Bénéfice", "remove": "Supprimer",
        "remove_escalation_title": "Supprimer l'escalade", "remove_escalation_body": "Supprimer cette escalade de vos données ?",
        "profit_summary": "{count} escalades | Investi : {paid} M ISK | Butin : {loot} M ISK | Bénéfice : {profit} M ISK",
        "move_system": "Déplacer {system}", "invalid_money_title": "Montant invalide",
        "invalid_money_body": "Saisissez un nombre ; utilisez une virgule ou un point pour les décimales.",
        "confirm_move_detected_price": "Prix détecté pour {system} : {price} M ISK. L'ajouter à Mes escalades ?",
        "my_remaining": "Temps restant", "my_expires_at": "Expiration approx.", "timer_expired": "Expirée",
        "investment_label": "INVESTISSEMENT", "loot_label": "BUTIN", "profit_label": "BÉNÉFICE",
        "faction_group": "Type d'escalade / faction PNJ", "faction_aliases": "Noms et abréviations reconnus, un par ligne :",
        "faction_unknown": "faction non reconnue", "reason_faction_disabled": "La faction PNJ détectée est désactivée",
        "reason_faction_unknown": "Aucune faction PNJ acceptée n'a été reconnue", "reason_faction_not_selected": "La faction PNJ détectée n'est pas sélectionnée",
        "complete_all_escalations": "Tout terminer", "remove_all_escalations": "Tout supprimer",
        "complete_all_title": "Terminer toutes les escalades ?", "complete_all_body": "Marquer les {count} escalades comme terminées ?",
        "remove_all_title": "Supprimer toutes les escalades ?", "remove_all_body": "Supprimer définitivement les {count} éléments ?",
        "progress_link_stargates": "Création du réseau de navigation…", "my_management_tab": "Escalades", "my_navigation_tab": "Navigation",
        "esi_client_id": "ID client de l'application :", "esi_callback": "URL de retour enregistrée :", "esi_developer_portal": "Portail développeur EVE",
        "esi_refresh_locations": "Actualiser les positions", "navigation_group": "Routes", "navigation_update_map": "Mettre à jour la carte",
        "navigation_map_required": "Les données de navigation manquent. Mettez la carte à jour pour télécharger le SDE actuel.",
        "navigation_map_updated": "Carte mise à jour. Les distances peuvent être calculées.",
        "history_unavailable_tooltip": "{system} est indisponible. Elle peut encore être acquise après un nouvel accord.",
        "fuel_passengers": "Passagers du conduit :", "navigation_target_option": "{system} — {remaining} — {jumps} — {light_years}",
        "invalid_duration_title": "Temps restant invalide", "invalid_duration_body": "Saisissez une durée comme 12h, 19hr ou 23hrs.",
        "manual_duration_placeholder": "Saisir le temps", "manual_duration_tooltip": "Aucun temps détecté pour ce système. Exemple : 12h",
    },
    "de": {
        "history_system": "System", "history_region": "Region", "alert_title": "Eskalation in {system}",
        "start_monitoring_attention": "HIER KLICKEN, UM DIE ÜBERWACHUNG ZU STARTEN", "play": "Abspielen",
        "show_private_channels": "Erkannte private Chats anzeigen", "clear_private_channels": "Gespeicherte private Chats löschen",
        "private_channels_cleared": "{count} private Chats aus der Liste entfernt.",
        "show_special_regions": "Spezial-, Wurmloch- und nicht verfügbare Regionen anzeigen",
        "history_offer": "Angebot", "tab_my_escalations": "Meine Eskalationen", "advanced_data_title": "Erweiterte Universumsdaten",
        "history_actions": "Aktionen", "buy_system": "{system} kaufen", "purchase_settings": "Kaufdaten",
        "my_status": "Status", "my_status_purchased": "Gekauft", "my_status_completed": "Abgeschlossen", "my_status_failed": "Fehlgeschlagen",
        "my_seller": "Verkäufer", "my_purchased_at": "Gekauft am", "my_profit": "Gewinn", "remove": "Entfernen",
        "remove_escalation_title": "Eskalation entfernen", "remove_escalation_body": "Diese Eskalation aus den Daten entfernen?",
        "profit_summary": "{count} Eskalationen | Investiert: {paid} M ISK | Beute: {loot} M ISK | Gewinn: {profit} M ISK",
        "move_system": "{system} verschieben", "invalid_money_title": "Ungültiger Betrag",
        "invalid_money_body": "Nur eine Zahl eingeben; Komma oder Punkt sind für Dezimalstellen möglich.",
        "confirm_move_detected_price": "Erkannter Preis für {system}: {price} M ISK. Zu Meine Eskalationen hinzufügen?",
        "my_remaining": "Verbleibende Zeit", "my_expires_at": "Ungefähres Ende", "timer_expired": "Abgelaufen",
        "investment_label": "INVESTITION", "loot_label": "BEUTE", "profit_label": "GEWINN",
        "faction_group": "Eskalationstyp / NPC-Fraktion", "faction_aliases": "Erkannte Namen und Abkürzungen, je eine pro Zeile:",
        "faction_unknown": "unbekannte Fraktion", "reason_faction_disabled": "Die erkannte NPC-Fraktion ist deaktiviert",
        "reason_faction_unknown": "Keine erlaubte NPC-Fraktion wurde erkannt", "reason_faction_not_selected": "Die erkannte NPC-Fraktion ist nicht ausgewählt",
        "complete_all_escalations": "Alle abschließen", "remove_all_escalations": "Alle entfernen",
        "complete_all_title": "Alle Eskalationen abschließen?", "complete_all_body": "Alle {count} Eskalationen als abgeschlossen markieren?",
        "remove_all_title": "Alle Eskalationen entfernen?", "remove_all_body": "Alle {count} Einträge dauerhaft entfernen?",
        "progress_link_stargates": "Sternentor-Navigation wird aufgebaut…", "my_management_tab": "Eskalationen", "my_navigation_tab": "Navigation",
        "esi_client_id": "Client-ID der Anwendung:", "esi_callback": "Registrierte Callback-URL:", "esi_developer_portal": "EVE-Entwicklerportal",
        "esi_refresh_locations": "Positionen aktualisieren", "navigation_update_map": "Navigationskarte aktualisieren",
        "navigation_map_required": "Navigationsdaten fehlen. Karte aktualisieren, um die aktuelle SDE zu laden.",
        "navigation_map_updated": "Karte aktualisiert. Entfernungen können berechnet werden.",
        "history_unavailable_tooltip": "{system} ist nicht verfügbar. Nach einer neuen Vereinbarung ist ein Kauf weiterhin möglich.",
        "fuel_passengers": "Conduit-Passagiere:", "navigation_target_option": "{system} — {remaining} — {jumps} — {light_years}",
        "invalid_duration_title": "Ungültige Restzeit", "invalid_duration_body": "Eine Dauer wie 12h, 19hr oder 23hrs eingeben.",
        "manual_duration_placeholder": "Zeit eingeben", "manual_duration_tooltip": "Für dieses System wurde keine Zeit erkannt. Beispiel: 12h",
    },
    "it": {
        "alert_title": "Escalation in {system}", "start_monitoring_attention": "CLICCA QUI PER AVVIARE IL MONITORAGGIO", "play": "Riproduci",
        "show_private_channels": "Mostra chat private rilevate", "clear_private_channels": "Cancella chat private salvate",
        "private_channels_cleared": "{count} chat private rimosse dall'elenco.",
        "show_special_regions": "Mostra regioni speciali, wormhole e non disponibili",
        "history_offer": "Riepilogo offerta", "tab_my_escalations": "Le mie escalation", "advanced_data_title": "Opzioni avanzate dati universo",
        "history_actions": "Azioni", "buy_system": "Acquista {system}", "purchase_settings": "Dati acquisto",
        "my_status": "Stato", "my_status_purchased": "Acquistata", "my_status_completed": "Completata", "my_status_failed": "Fallita",
        "my_seller": "Venditore", "my_purchased_at": "Acquistata il", "my_profit": "Profitto", "remove": "Rimuovi",
        "remove_escalation_title": "Rimuovi escalation", "remove_escalation_body": "Rimuovere questa escalation dai dati?",
        "profit_summary": "{count} escalation | Investito: {paid} M ISK | Bottino: {loot} M ISK | Profitto: {profit} M ISK",
        "move_system": "Sposta {system}", "invalid_money_title": "Importo non valido",
        "invalid_money_body": "Inserisci un numero; usa virgola o punto per i decimali.",
        "confirm_move_detected_price": "Prezzo rilevato per {system}: {price} M ISK. Aggiungerla a Le mie escalation?",
        "my_remaining": "Tempo rimanente", "my_expires_at": "Scadenza appross.", "timer_expired": "Scaduta",
        "investment_label": "INVESTIMENTO", "loot_label": "BOTTINO", "profit_label": "PROFITTO",
        "faction_group": "Tipo escalation / fazione NPC", "faction_aliases": "Nomi e abbreviazioni riconosciuti, uno per riga:",
        "faction_unknown": "fazione non riconosciuta", "reason_faction_disabled": "La fazione NPC rilevata è disattivata",
        "reason_faction_unknown": "Nessuna fazione NPC accettata riconosciuta", "reason_faction_not_selected": "La fazione NPC rilevata non è selezionata",
        "complete_all_escalations": "Completa tutte", "remove_all_escalations": "Rimuovi tutte",
        "complete_all_title": "Completare tutte le escalation?", "complete_all_body": "Contrassegnare tutte le {count} escalation come completate?",
        "remove_all_title": "Rimuovere tutte le escalation?", "remove_all_body": "Rimuovere definitivamente tutti i {count} elementi?",
        "progress_link_stargates": "Creazione rete di navigazione…", "my_management_tab": "Escalation", "my_navigation_tab": "Navigazione",
        "esi_client_id": "Client ID dell'applicazione:", "esi_callback": "URL callback registrato:", "esi_developer_portal": "Portale sviluppatori EVE",
        "esi_refresh_locations": "Aggiorna posizioni", "navigation_update_map": "Aggiorna mappa di navigazione",
        "navigation_map_required": "Mancano i dati di navigazione. Aggiorna la mappa per scaricare l'SDE corrente.",
        "navigation_map_updated": "Mappa aggiornata. Ora è possibile calcolare le distanze.",
        "history_unavailable_tooltip": "{system} non è disponibile. Può ancora essere acquistata dopo un nuovo accordo.",
        "fuel_passengers": "Passeggeri conduit:", "navigation_target_option": "{system} — {remaining} — {jumps} — {light_years}",
        "invalid_duration_title": "Tempo rimanente non valido", "invalid_duration_body": "Inserisci una durata come 12h, 19hr o 23hrs.",
        "manual_duration_placeholder": "Inserisci il tempo", "manual_duration_tooltip": "Nessun tempo rilevato per questo sistema. Esempio: 12h",
    },
    "ru": {
        "start_monitoring_attention": "НАЖМИТЕ, ЧТОБЫ НАЧАТЬ МОНИТОРИНГ", "play": "Воспроизвести",
        "show_private_channels": "Показать найденные приватные чаты", "clear_private_channels": "Очистить сохранённые приватные чаты",
        "private_channels_cleared": "Из списка удалено приватных чатов: {count}.",
        "show_special_regions": "Показать особые, червоточинные и недоступные регионы",
        "history_offer": "Сводка предложения", "tab_my_escalations": "Мои экспедиции", "advanced_data_title": "Расширенные настройки данных вселенной",
        "history_actions": "Действия", "buy_system": "Купить {system}", "purchase_settings": "Данные покупки",
        "my_status": "Статус", "my_status_purchased": "Куплена", "my_status_completed": "Завершена", "my_status_failed": "Провалена",
        "my_seller": "Продавец", "my_purchased_at": "Время покупки", "my_profit": "Прибыль", "remove": "Удалить",
        "remove_escalation_title": "Удалить экспедицию", "remove_escalation_body": "Удалить эту экспедицию из данных?",
        "profit_summary": "Экспедиций: {count} | Вложено: {paid} M ISK | Добыча: {loot} M ISK | Прибыль: {profit} M ISK",
        "move_system": "Переместить {system}", "invalid_money_title": "Неверная сумма",
        "invalid_money_body": "Введите число; дробную часть можно отделить запятой или точкой.",
        "confirm_move_detected_price": "Цена для {system}: {price} M ISK. Добавить в Мои экспедиции?",
        "my_remaining": "Осталось времени", "my_expires_at": "Примерное окончание", "timer_expired": "Истекла",
        "investment_label": "ВЛОЖЕНИЯ", "loot_label": "ДОБЫЧА", "profit_label": "ПРИБЫЛЬ",
        "faction_group": "Тип экспедиции / фракция NPC", "faction_aliases": "Распознаваемые названия и сокращения, по одному в строке:",
        "faction_unknown": "неизвестная фракция", "reason_faction_disabled": "Найденная фракция NPC отключена",
        "reason_faction_unknown": "Допустимая фракция NPC не распознана", "reason_faction_not_selected": "Найдена другая фракция NPC",
        "complete_all_escalations": "Завершить все", "remove_all_escalations": "Удалить все",
        "complete_all_title": "Завершить все экспедиции?", "complete_all_body": "Отметить все экспедиции ({count}) завершёнными?",
        "remove_all_title": "Удалить все экспедиции?", "remove_all_body": "Навсегда удалить все элементы ({count})?",
        "progress_link_stargates": "Создание сети звёздных врат…", "my_management_tab": "Экспедиции", "my_navigation_tab": "Навигация",
        "esi_client_id": "Client ID приложения:", "esi_callback": "Зарегистрированный callback URL:", "esi_developer_portal": "Портал разработчиков EVE",
        "esi_refresh_locations": "Обновить местоположения", "navigation_update_map": "Обновить карту навигации",
        "navigation_map_required": "Нет данных навигации. Обновите карту, чтобы загрузить актуальную SDE.",
        "navigation_map_updated": "Карта обновлена. Теперь можно рассчитывать расстояния.",
        "history_unavailable_tooltip": "{system} недоступна. Её можно приобрести после новой договорённости.",
        "fuel_passengers": "Пассажиры conduit:", "navigation_target_option": "{system} — {remaining} — {jumps} — {light_years}",
        "invalid_duration_title": "Неверное оставшееся время", "invalid_duration_body": "Введите время, например 12h, 19hr или 23hrs.",
        "manual_duration_placeholder": "Введите время", "manual_duration_tooltip": "Для этой системы время не найдено. Пример: 12h",
    },
    "zh-CN": {
        "start_monitoring_attention": "点击这里开始监控", "play": "播放", "show_private_channels": "显示检测到的私聊",
        "clear_private_channels": "清除已保存的私聊", "private_channels_cleared": "已从列表移除 {count} 个私聊。",
        "show_special_regions": "显示特殊、虫洞和不可用星域", "history_offer": "报价摘要", "tab_my_escalations": "我的远征",
        "advanced_data_title": "高级宇宙数据选项", "history_actions": "操作", "buy_system": "购买 {system}", "purchase_settings": "购买设置",
        "my_status": "状态", "my_status_purchased": "已购买", "my_status_completed": "已完成", "my_status_failed": "失败",
        "my_seller": "卖家", "my_purchased_at": "购买时间", "my_profit": "利润", "remove": "移除",
        "remove_escalation_title": "移除远征", "remove_escalation_body": "从记录中移除此远征？",
        "profit_summary": "{count} 个远征 | 投入：{paid} M ISK | 掉落：{loot} M ISK | 利润：{profit} M ISK",
        "move_system": "移动 {system}", "invalid_money_title": "金额无效", "invalid_money_body": "请输入数字；小数可使用逗号或句点。",
        "confirm_move_detected_price": "{system} 的价格为 {price} M ISK。添加到我的远征？",
        "my_remaining": "剩余时间", "my_expires_at": "预计到期", "timer_expired": "已到期",
        "investment_label": "投入", "loot_label": "掉落", "profit_label": "利润",
        "faction_group": "远征类型 / NPC 势力", "faction_aliases": "可识别的名称和缩写，每行一个：", "faction_unknown": "未识别势力",
        "reason_faction_disabled": "检测到的 NPC 势力已禁用", "reason_faction_unknown": "未识别到允许的 NPC 势力",
        "reason_faction_not_selected": "检测到的 NPC 势力不是当前选择", "complete_all_escalations": "全部完成",
        "remove_all_escalations": "全部移除", "complete_all_title": "完成全部远征？", "complete_all_body": "将 {count} 个远征标记为已完成？",
        "remove_all_title": "移除全部远征？", "remove_all_body": "永久移除全部 {count} 个项目？",
        "progress_link_stargates": "正在创建星门导航网络…", "my_management_tab": "远征", "my_navigation_tab": "导航",
        "esi_client_id": "应用 Client ID：", "esi_callback": "已注册回调 URL：", "esi_developer_portal": "EVE 开发者门户",
        "esi_refresh_locations": "刷新角色位置", "navigation_update_map": "更新导航地图",
        "navigation_map_required": "缺少导航数据。请更新地图以下载当前 SDE。", "navigation_map_updated": "地图已更新，现在可以计算距离。",
        "history_unavailable_tooltip": "{system} 当前不可用，达成新协议后仍可购买。", "fuel_passengers": "Conduit 乘员：",
        "navigation_target_option": "{system} — {remaining} — {jumps} — {light_years}",
        "invalid_duration_title": "剩余时间无效", "invalid_duration_body": "请输入 12h、19hr 或 23hrs 等时长。",
        "manual_duration_placeholder": "输入时间", "manual_duration_tooltip": "未检测到该星系的时间。例如：12h",
    },
}

for _language, _values in _V050_INTERFACE_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_V050_INTERFACE_TRANSLATIONS["en"])



_V051_TRANSLATIONS = {
    "en": {
        "buyer_characters_load": "Load characters",
        "manual_add_group": "Add escalations manually",
        "manual_add_placeholder": "wts 10-10 angel NZW WSK UALX 1DQ 3L3N ZD1 150mi 23hrs",
        "manual_add_button": "Add escalations",
        "manual_add_error_title": "No escalation found",
        "manual_add_error_body": "No valid solar system was recognized. Update the universe map or check the system names.",
        "manual_entry_author": "Manual entry",
        "manual_entry_channel": "Manual",
        "manual_add_success": "{count} escalation(s) added manually.",
        "history_state_manual": "{system} — Added manually",
        "history_manual_tooltip": "{system} was added manually and is already in My Escalations.",
        "import_escalations": "Import escalations",
        "export_escalations": "Export escalations",
        "import_escalations_title": "Import PEARL escalations",
        "export_escalations_title": "Export PEARL escalations",
        "pea_transfer_filter": "PEARL transfer file (*.json)",
        "export_escalations_error": "Could not export the file:\n{error}",
        "import_escalations_error": "Could not import the file:\n{error}",
        "export_escalations_success": "Exported {count} escalation(s) to:\n{path}",
        "import_escalations_success": (
            "Imported {imported} escalation(s). Replaced: {replaced}. "
            "Expired: {expired}. Without a valid timer: {undefined}."
        ),
        "help_history_body": (
            "<b>How purchases are detected</b><br>"
            "Buy orders from the channels selected in Monitoring appear here. Mark your buyer characters in Filters. "
            "When one of them replies with a system name and <b>x</b>, PEARL moves that escalation to My Escalations automatically.<br><br>"
            "If another player bought it, the action becomes unavailable. You can still click it if the purchase was yours and was not detected.<br><br>"
            "<b>Important</b><br>PEARL never sends messages to EVE. It only reads and interprets chatlogs. "
            "You can also add offers manually in My Escalations, then use Navigation for gates and Black Ops conduits."
        ),
    },
    "pt-BR": {
        "buyer_characters_load": "Carregar personagens",
        "manual_add_group": "Adicionar escalations manualmente",
        "manual_add_placeholder": "wts 10-10 angel NZW WSK UALX 1DQ 3L3N ZD1 150mi 23hrs",
        "manual_add_button": "Adicionar escalations",
        "manual_add_error_title": "Nenhuma escalation encontrada",
        "manual_add_error_body": "Nenhum sistema solar válido foi reconhecido. Atualize o mapa do universo ou confira os nomes dos sistemas.",
        "manual_entry_author": "Entrada manual",
        "manual_entry_channel": "Manual",
        "manual_add_success": "{count} escalation(s) adicionada(s) manualmente.",
        "history_state_manual": "{system} — Adicionado manualmente",
        "history_manual_tooltip": "{system} foi adicionado manualmente e já está em Minhas Escalations.",
        "import_escalations": "Importar escalations",
        "export_escalations": "Exportar escalations",
        "import_escalations_title": "Importar escalations do PEARL",
        "export_escalations_title": "Exportar escalations do PEARL",
        "pea_transfer_filter": "Arquivo de transferência do PEARL (*.json)",
        "export_escalations_error": "Não foi possível exportar o arquivo:\n{error}",
        "import_escalations_error": "Não foi possível importar o arquivo:\n{error}",
        "export_escalations_success": "Foram exportadas {count} escalation(s) para:\n{path}",
        "import_escalations_success": (
            "Foram importadas {imported} escalation(s). Substituídas: {replaced}. "
            "Expiradas: {expired}. Sem horário válido: {undefined}."
        ),
        "help_history_body": (
            "<b>Como as compras são identificadas</b><br>"
            "As ordens dos canais selecionados em Monitoramento aparecem aqui. Marque seus personagens compradores em Filtros. "
            "Quando um deles responder com o nome do sistema e <b>x</b>, o PEARL envia a escalation automaticamente para Minhas Escalations.<br><br>"
            "Se outro jogador comprar, a ação fica indisponível. Você ainda pode clicar nela caso a compra tenha sido sua e não tenha sido identificada.<br><br>"
            "<b>Importante</b><br>O PEARL não envia mensagens no EVE. Ele apenas lê e interpreta os chatlogs. "
            "Também é possível adicionar ofertas manualmente em Minhas Escalations e usar Navegação para gates e conduits de Black Ops."
        ),
    },
    "es": {
        "buyer_characters_load": "Cargar personajes",
        "manual_add_group": "Añadir escalations manualmente",
        "manual_add_placeholder": "wts 10-10 angel NZW WSK UALX 1DQ 3L3N ZD1 150mi 23hrs",
        "manual_add_button": "Añadir escalations",
        "manual_add_error_title": "No se encontró ninguna escalation",
        "manual_add_error_body": "No se reconoció ningún sistema solar válido. Actualiza el mapa o revisa los nombres.",
        "manual_entry_author": "Entrada manual", "manual_entry_channel": "Manual",
        "manual_add_success": "Se añadieron manualmente {count} escalation(s).",
        "history_state_manual": "{system} — Añadida manualmente",
        "history_manual_tooltip": "{system} fue añadida manualmente y ya está en Mis Escalations.",
        "import_escalations": "Importar escalations", "export_escalations": "Exportar escalations",
        "import_escalations_title": "Importar escalations de PEARL", "export_escalations_title": "Exportar escalations de PEARL",
        "pea_transfer_filter": "Archivo de transferencia de PEARL (*.json)",
        "export_escalations_error": "No se pudo exportar el archivo:\n{error}", "import_escalations_error": "No se pudo importar el archivo:\n{error}",
        "export_escalations_success": "Se exportaron {count} escalation(s) a:\n{path}",
        "import_escalations_success": "Importadas: {imported}. Reemplazadas: {replaced}. Expiradas: {expired}. Sin hora válida: {undefined}.",
        "help_history_body": "<b>Detección de compras</b><br>Las ofertas de los canales seleccionados en Monitorización aparecen aquí. Marca tus compradores en Filtros. Cuando uno responda con el sistema y <b>x</b>, PEARL moverá la escalation a Mis Escalations.<br><br>Si otro jugador la compra, la acción queda no disponible, pero puedes pulsarla si la compra fue tuya.<br><br><b>Importante</b><br>PEARL nunca envía mensajes al juego, solo lee los chatlogs. También puedes añadir ofertas manualmente y usar Navegación para gates y conduits de Black Ops.",
    },
    "fr": {
        "buyer_characters_load": "Charger les personnages", "manual_add_group": "Ajouter des escalations manuellement",
        "manual_add_placeholder": "wts 10-10 angel NZW WSK UALX 1DQ 3L3N ZD1 150mi 23hrs", "manual_add_button": "Ajouter les escalations",
        "manual_add_error_title": "Aucune escalation trouvée", "manual_add_error_body": "Aucun système solaire valide n'a été reconnu. Mettez la carte à jour ou vérifiez les noms.",
        "manual_entry_author": "Saisie manuelle", "manual_entry_channel": "Manuel", "manual_add_success": "{count} escalation(s) ajoutée(s) manuellement.",
        "history_state_manual": "{system} — Ajoutée manuellement", "history_manual_tooltip": "{system} a été ajoutée manuellement et se trouve déjà dans Mes Escalations.",
        "import_escalations": "Importer les escalations", "export_escalations": "Exporter les escalations",
        "import_escalations_title": "Importer les escalations PEARL", "export_escalations_title": "Exporter les escalations PEARL",
        "pea_transfer_filter": "Fichier de transfert PEARL (*.json)", "export_escalations_error": "Impossible d'exporter le fichier :\n{error}",
        "import_escalations_error": "Impossible d'importer le fichier :\n{error}", "export_escalations_success": "{count} escalation(s) exportée(s) vers :\n{path}",
        "import_escalations_success": "Importées : {imported}. Remplacées : {replaced}. Expirées : {expired}. Sans heure valide : {undefined}.",
        "help_history_body": "<b>Détection des achats</b><br>Les offres des canaux sélectionnés dans Surveillance apparaissent ici. Cochez vos acheteurs dans Filtres. Lorsqu'un personnage répond avec le système et <b>x</b>, PEARL déplace l'escalation vers Mes Escalations.<br><br>Si un autre joueur l'achète, l'action devient indisponible, mais vous pouvez toujours cliquer si l'achat était le vôtre.<br><br><b>Important</b><br>PEARL n'envoie aucun message dans le jeu, il lit uniquement les chatlogs. Vous pouvez aussi ajouter les offres manuellement et utiliser Navigation pour les gates et conduits Black Ops.",
    },
    "de": {
        "buyer_characters_load": "Charaktere laden", "manual_add_group": "Escalations manuell hinzufügen",
        "manual_add_placeholder": "wts 10-10 angel NZW WSK UALX 1DQ 3L3N ZD1 150mi 23hrs", "manual_add_button": "Escalations hinzufügen",
        "manual_add_error_title": "Keine Escalation gefunden", "manual_add_error_body": "Es wurde kein gültiges Sonnensystem erkannt. Aktualisiere die Karte oder prüfe die Namen.",
        "manual_entry_author": "Manueller Eintrag", "manual_entry_channel": "Manuell", "manual_add_success": "{count} Escalation(s) manuell hinzugefügt.",
        "history_state_manual": "{system} — Manuell hinzugefügt", "history_manual_tooltip": "{system} wurde manuell hinzugefügt und ist bereits unter Meine Escalations.",
        "import_escalations": "Escalations importieren", "export_escalations": "Escalations exportieren",
        "import_escalations_title": "PEARL-Escalations importieren", "export_escalations_title": "PEARL-Escalations exportieren",
        "pea_transfer_filter": "PEARL-Transferdatei (*.json)", "export_escalations_error": "Datei konnte nicht exportiert werden:\n{error}",
        "import_escalations_error": "Datei konnte nicht importiert werden:\n{error}", "export_escalations_success": "{count} Escalation(s) exportiert nach:\n{path}",
        "import_escalations_success": "Importiert: {imported}. Ersetzt: {replaced}. Abgelaufen: {expired}. Ohne gültige Zeit: {undefined}.",
        "help_history_body": "<b>Kauferkennung</b><br>Angebote aus den unter Überwachung gewählten Kanälen erscheinen hier. Markiere deine Käufer unter Filter. Antwortet einer mit Systemname und <b>x</b>, verschiebt PEARL die Escalation automatisch zu Meine Escalations.<br><br>Kauft ein anderer Spieler, wird die Aktion deaktiviert. Du kannst sie trotzdem anklicken, falls der Kauf dir gehörte.<br><br><b>Wichtig</b><br>PEARL sendet keine Nachrichten im Spiel, sondern liest nur Chatlogs. Angebote können auch manuell hinzugefügt und über Navigation für Gates und Black-Ops-Conduits geplant werden.",
    },
    "it": {
        "buyer_characters_load": "Carica personaggi", "manual_add_group": "Aggiungi escalation manualmente",
        "manual_add_placeholder": "wts 10-10 angel NZW WSK UALX 1DQ 3L3N ZD1 150mi 23hrs", "manual_add_button": "Aggiungi escalation",
        "manual_add_error_title": "Nessuna escalation trovata", "manual_add_error_body": "Non è stato riconosciuto alcun sistema solare valido. Aggiorna la mappa o controlla i nomi.",
        "manual_entry_author": "Inserimento manuale", "manual_entry_channel": "Manuale", "manual_add_success": "{count} escalation aggiunta/e manualmente.",
        "history_state_manual": "{system} — Aggiunta manualmente", "history_manual_tooltip": "{system} è stata aggiunta manualmente ed è già in Le mie escalation.",
        "import_escalations": "Importa escalation", "export_escalations": "Esporta escalation",
        "import_escalations_title": "Importa escalation PEARL", "export_escalations_title": "Esporta escalation PEARL",
        "pea_transfer_filter": "File di trasferimento PEARL (*.json)", "export_escalations_error": "Impossibile esportare il file:\n{error}",
        "import_escalations_error": "Impossibile importare il file:\n{error}", "export_escalations_success": "Esportate {count} escalation in:\n{path}",
        "import_escalations_success": "Importate: {imported}. Sostituite: {replaced}. Scadute: {expired}. Senza orario valido: {undefined}.",
        "help_history_body": "<b>Rilevamento degli acquisti</b><br>Le offerte dei canali selezionati in Monitoraggio appaiono qui. Seleziona i tuoi compratori in Filtri. Quando uno risponde con il sistema e <b>x</b>, PEARL sposta automaticamente l'escalation in Le mie escalation.<br><br>Se la compra un altro giocatore, l'azione diventa non disponibile, ma puoi comunque cliccarla se l'acquisto era tuo.<br><br><b>Importante</b><br>PEARL non invia messaggi nel gioco, legge soltanto i chatlog. Puoi anche aggiungere offerte manualmente e usare Navigazione per gate e conduit Black Ops.",
    },
    "ru": {
        "buyer_characters_load": "Загрузить персонажей", "manual_add_group": "Добавить эскалации вручную",
        "manual_add_placeholder": "wts 10-10 angel NZW WSK UALX 1DQ 3L3N ZD1 150mi 23hrs", "manual_add_button": "Добавить эскалации",
        "manual_add_error_title": "Эскалация не найдена", "manual_add_error_body": "Допустимая солнечная система не распознана. Обновите карту или проверьте названия.",
        "manual_entry_author": "Ручная запись", "manual_entry_channel": "Вручную", "manual_add_success": "Вручную добавлено: {count}.",
        "history_state_manual": "{system} — Добавлено вручную", "history_manual_tooltip": "{system} добавлена вручную и уже находится в разделе Мои эскалации.",
        "import_escalations": "Импорт эскалаций", "export_escalations": "Экспорт эскалаций",
        "import_escalations_title": "Импорт эскалаций PEARL", "export_escalations_title": "Экспорт эскалаций PEARL",
        "pea_transfer_filter": "Файл переноса PEARL (*.json)", "export_escalations_error": "Не удалось экспортировать файл:\n{error}",
        "import_escalations_error": "Не удалось импортировать файл:\n{error}", "export_escalations_success": "Экспортировано: {count}. Файл:\n{path}",
        "import_escalations_success": "Импортировано: {imported}. Заменено: {replaced}. Истекло: {expired}. Без времени: {undefined}.",
        "help_history_body": "<b>Определение покупок</b><br>Здесь появляются предложения из каналов, выбранных в Мониторинге. Отметьте покупателей в Фильтрах. Когда один из них ответит названием системы и <b>x</b>, PEARL автоматически перенесёт эскалацию в Мои эскалации.<br><br>Если её купил другой игрок, действие станет недоступным, но его можно нажать, если покупка была вашей.<br><br><b>Важно</b><br>PEARL не отправляет сообщения в игру, а только читает chatlog. Предложения также можно добавлять вручную и использовать Навигацию для ворот и Black Ops conduit.",
    },
    "zh-CN": {
        "buyer_characters_load": "加载角色", "manual_add_group": "手动添加远征",
        "manual_add_placeholder": "wts 10-10 angel NZW WSK UALX 1DQ 3L3N ZD1 150mi 23hrs", "manual_add_button": "添加远征",
        "manual_add_error_title": "未找到远征", "manual_add_error_body": "未识别出有效星系。请更新宇宙地图或检查星系名称。",
        "manual_entry_author": "手动录入", "manual_entry_channel": "手动", "manual_add_success": "已手动添加 {count} 个远征。",
        "history_state_manual": "{system} — 手动添加", "history_manual_tooltip": "{system} 已手动添加，并已进入我的远征。",
        "import_escalations": "导入远征", "export_escalations": "导出远征",
        "import_escalations_title": "导入 PEARL 远征", "export_escalations_title": "导出 PEARL 远征",
        "pea_transfer_filter": "PEARL 传输文件 (*.json)", "export_escalations_error": "无法导出文件：\n{error}",
        "import_escalations_error": "无法导入文件：\n{error}", "export_escalations_success": "已导出 {count} 个远征到：\n{path}",
        "import_escalations_success": "已导入：{imported}。已替换：{replaced}。已过期：{expired}。无有效时间：{undefined}。",
        "help_history_body": "<b>购买识别</b><br>监控页所选频道中的报价会显示在这里。在筛选页勾选你的买家角色。当其中一个角色回复星系名和 <b>x</b> 时，PEARL 会自动把远征移到我的远征。<br><br>如果其他玩家买走，操作会变为不可用；若实际是你购买但未识别，仍可手动点击。<br><br><b>重要</b><br>PEARL 不会向游戏发送消息，只读取并解析聊天日志。你也可以手动添加报价，并在导航页规划星门和 Black Ops conduit。",
    },
}

for _language, _values in _V051_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_V051_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V051_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_V052_TRANSLATIONS = {
    "en": {
        "mail_sync_group": "EVE Mail cloud sync",
        "mail_sync_sender": "Sending character:",
        "mail_sync_receiver": "Receiving character:",
        "mail_sync_send": "Save to EVE Mail",
        "mail_sync_load": "Load from EVE Mail",
        "mail_sync_hint": "Choose who sends and whose mailbox stores the sync. Both fields may use the same character. Reconnect older ESI characters once to grant mail access.",
        "mail_sync_reconnect_short": "reconnect for mail",
        "mail_sync_title": "EVE Mail sync",
        "mail_sync_select_characters": "Connect and select the sending and receiving ESI characters first.",
        "mail_sync_reconnect": "Reconnect {name} through EVE SSO to grant the new mail permission.",
        "mail_sync_busy": "An EVE Mail sync is already running.",
        "mail_sync_failed": "EVE Mail sync failed:\n{error}",
        "mail_sync_cancelled": "EVE Mail sync was cancelled.",
        "mail_sync_sending": "Sending {parts} EVE Mail part(s)…",
        "mail_sync_sent": "Sync saved successfully in {parts} EVE Mail part(s).",
        "mail_sync_loading": "Searching the receiving character's EVE Mail…",
        "mail_sync_loaded": "EVE Mail sync loaded. Imported: {imported}. Replaced: {replaced}. Expired: {expired}. Undefined time: {undefined}.",
    },
    "pt-BR": {
        "mail_sync_group": "Sincronização em nuvem pelo EVE Mail",
        "mail_sync_sender": "Personagem que envia:",
        "mail_sync_receiver": "Personagem que recebe:",
        "mail_sync_send": "Salvar no EVE Mail",
        "mail_sync_load": "Carregar do EVE Mail",
        "mail_sync_hint": "Escolha quem envia e em qual caixa de correio a sincronização ficará salva. Os dois campos podem usar o mesmo personagem. Reconecte personagens ESI antigos uma vez para liberar o acesso ao EVE Mail.",
        "mail_sync_reconnect_short": "reconectar para mail",
        "mail_sync_title": "Sincronização pelo EVE Mail",
        "mail_sync_select_characters": "Conecte e selecione primeiro os personagens ESI que enviam e recebem.",
        "mail_sync_reconnect": "Reconecte {name} pelo EVE SSO para autorizar a nova permissão de EVE Mail.",
        "mail_sync_busy": "Já existe uma sincronização por EVE Mail em andamento.",
        "mail_sync_failed": "A sincronização por EVE Mail falhou:\n{error}",
        "mail_sync_cancelled": "A sincronização por EVE Mail foi cancelada.",
        "mail_sync_sending": "Enviando {parts} parte(s) pelo EVE Mail…",
        "mail_sync_sent": "Sincronização salva com sucesso em {parts} EVE Mail(s).",
        "mail_sync_loading": "Procurando a sincronização no EVE Mail do personagem que recebe…",
        "mail_sync_loaded": "Sincronização carregada. Importadas: {imported}. Substituídas: {replaced}. Expiradas: {expired}. Sem horário: {undefined}.",
    },
    "es": {
        "mail_sync_group": "Sincronización en la nube por EVE Mail",
        "mail_sync_sender": "Personaje remitente:",
        "mail_sync_receiver": "Personaje receptor:",
        "mail_sync_send": "Guardar en EVE Mail",
        "mail_sync_load": "Cargar desde EVE Mail",
        "mail_sync_hint": "Elige quién envía y qué buzón guarda la sincronización. Ambos campos pueden usar el mismo personaje. Vuelve a conectar personajes ESI antiguos una vez para autorizar el correo.",
        "mail_sync_reconnect_short": "reconectar para correo",
        "mail_sync_title": "Sincronización por EVE Mail",
        "mail_sync_select_characters": "Conecta y selecciona primero los personajes ESI remitente y receptor.",
        "mail_sync_reconnect": "Vuelve a conectar a {name} mediante EVE SSO para autorizar el nuevo permiso de correo.",
        "mail_sync_busy": "Ya hay una sincronización por EVE Mail en curso.",
        "mail_sync_failed": "Falló la sincronización por EVE Mail:\n{error}",
        "mail_sync_cancelled": "La sincronización por EVE Mail fue cancelada.",
        "mail_sync_sending": "Enviando {parts} parte(s) por EVE Mail…",
        "mail_sync_sent": "Sincronización guardada correctamente en {parts} EVE Mail(s).",
        "mail_sync_loading": "Buscando la sincronización en el EVE Mail del receptor…",
        "mail_sync_loaded": "Sincronización cargada. Importadas: {imported}. Reemplazadas: {replaced}. Caducadas: {expired}. Sin hora: {undefined}.",
    },
    "fr": {
        "mail_sync_group": "Synchronisation cloud par EVE Mail",
        "mail_sync_sender": "Personnage expéditeur :",
        "mail_sync_receiver": "Personnage destinataire :",
        "mail_sync_send": "Enregistrer dans EVE Mail",
        "mail_sync_load": "Charger depuis EVE Mail",
        "mail_sync_hint": "Choisissez l'expéditeur et la boîte qui stocke la synchronisation. Les deux champs peuvent utiliser le même personnage. Reconnectez une fois les anciens personnages ESI pour autoriser le courrier.",
        "mail_sync_reconnect_short": "reconnexion mail requise",
        "mail_sync_title": "Synchronisation EVE Mail",
        "mail_sync_select_characters": "Connectez et sélectionnez d'abord les personnages ESI expéditeur et destinataire.",
        "mail_sync_reconnect": "Reconnectez {name} via EVE SSO pour autoriser la nouvelle permission de courrier.",
        "mail_sync_busy": "Une synchronisation EVE Mail est déjà en cours.",
        "mail_sync_failed": "Échec de la synchronisation EVE Mail :\n{error}",
        "mail_sync_cancelled": "La synchronisation EVE Mail a été annulée.",
        "mail_sync_sending": "Envoi de {parts} partie(s) par EVE Mail…",
        "mail_sync_sent": "Synchronisation enregistrée dans {parts} EVE Mail(s).",
        "mail_sync_loading": "Recherche dans l'EVE Mail du destinataire…",
        "mail_sync_loaded": "Synchronisation chargée. Importées : {imported}. Remplacées : {replaced}. Expirées : {expired}. Sans heure : {undefined}.",
    },
    "de": {
        "mail_sync_group": "Cloud-Synchronisierung per EVE Mail",
        "mail_sync_sender": "Sendender Charakter:",
        "mail_sync_receiver": "Empfangender Charakter:",
        "mail_sync_send": "In EVE Mail speichern",
        "mail_sync_load": "Aus EVE Mail laden",
        "mail_sync_hint": "Wähle Absender und Postfach für die Synchronisierung. Beide Felder dürfen denselben Charakter verwenden. Ältere ESI-Charaktere einmal neu verbinden, um Mailzugriff zu gewähren.",
        "mail_sync_reconnect_short": "für Mail neu verbinden",
        "mail_sync_title": "EVE-Mail-Synchronisierung",
        "mail_sync_select_characters": "Verbinde und wähle zuerst den sendenden und empfangenden ESI-Charakter.",
        "mail_sync_reconnect": "Verbinde {name} erneut über EVE SSO, um die neue Mailberechtigung zu gewähren.",
        "mail_sync_busy": "Eine EVE-Mail-Synchronisierung läuft bereits.",
        "mail_sync_failed": "EVE-Mail-Synchronisierung fehlgeschlagen:\n{error}",
        "mail_sync_cancelled": "Die EVE-Mail-Synchronisierung wurde abgebrochen.",
        "mail_sync_sending": "{parts} EVE-Mail-Teil(e) werden gesendet…",
        "mail_sync_sent": "Synchronisierung erfolgreich in {parts} EVE-Mail(s) gespeichert.",
        "mail_sync_loading": "EVE Mail des empfangenden Charakters wird durchsucht…",
        "mail_sync_loaded": "Synchronisierung geladen. Importiert: {imported}. Ersetzt: {replaced}. Abgelaufen: {expired}. Ohne Zeit: {undefined}.",
    },
    "it": {
        "mail_sync_group": "Sincronizzazione cloud tramite EVE Mail",
        "mail_sync_sender": "Personaggio mittente:",
        "mail_sync_receiver": "Personaggio destinatario:",
        "mail_sync_send": "Salva in EVE Mail",
        "mail_sync_load": "Carica da EVE Mail",
        "mail_sync_hint": "Scegli chi invia e quale casella conserva la sincronizzazione. I due campi possono usare lo stesso personaggio. Riconnetti una volta i vecchi personaggi ESI per autorizzare la posta.",
        "mail_sync_reconnect_short": "riconnetti per la posta",
        "mail_sync_title": "Sincronizzazione EVE Mail",
        "mail_sync_select_characters": "Connetti e seleziona prima i personaggi ESI mittente e destinatario.",
        "mail_sync_reconnect": "Riconnetti {name} tramite EVE SSO per autorizzare il nuovo permesso di posta.",
        "mail_sync_busy": "È già in corso una sincronizzazione EVE Mail.",
        "mail_sync_failed": "Sincronizzazione EVE Mail non riuscita:\n{error}",
        "mail_sync_cancelled": "La sincronizzazione EVE Mail è stata annullata.",
        "mail_sync_sending": "Invio di {parts} parte/i tramite EVE Mail…",
        "mail_sync_sent": "Sincronizzazione salvata in {parts} EVE Mail.",
        "mail_sync_loading": "Ricerca nell'EVE Mail del destinatario…",
        "mail_sync_loaded": "Sincronizzazione caricata. Importate: {imported}. Sostituite: {replaced}. Scadute: {expired}. Senza orario: {undefined}.",
    },
    "ru": {
        "mail_sync_group": "Облачная синхронизация через EVE Mail",
        "mail_sync_sender": "Персонаж-отправитель:",
        "mail_sync_receiver": "Персонаж-получатель:",
        "mail_sync_send": "Сохранить в EVE Mail",
        "mail_sync_load": "Загрузить из EVE Mail",
        "mail_sync_hint": "Выберите отправителя и почтовый ящик для хранения синхронизации. В обоих полях можно выбрать одного персонажа. Старых ESI-персонажей нужно один раз переподключить для доступа к почте.",
        "mail_sync_reconnect_short": "переподключить для почты",
        "mail_sync_title": "Синхронизация EVE Mail",
        "mail_sync_select_characters": "Сначала подключите и выберите ESI-персонажей отправителя и получателя.",
        "mail_sync_reconnect": "Переподключите {name} через EVE SSO, чтобы выдать новое разрешение на почту.",
        "mail_sync_busy": "Синхронизация EVE Mail уже выполняется.",
        "mail_sync_failed": "Ошибка синхронизации EVE Mail:\n{error}",
        "mail_sync_cancelled": "Синхронизация EVE Mail отменена.",
        "mail_sync_sending": "Отправка частей через EVE Mail: {parts}…",
        "mail_sync_sent": "Синхронизация сохранена в {parts} письме(ах) EVE Mail.",
        "mail_sync_loading": "Поиск синхронизации в почте персонажа-получателя…",
        "mail_sync_loaded": "Синхронизация загружена. Импортировано: {imported}. Заменено: {replaced}. Истекло: {expired}. Без времени: {undefined}.",
    },
    "zh-CN": {
        "mail_sync_group": "通过 EVE Mail 云同步",
        "mail_sync_sender": "发送角色：",
        "mail_sync_receiver": "接收角色：",
        "mail_sync_send": "保存到 EVE Mail",
        "mail_sync_load": "从 EVE Mail 加载",
        "mail_sync_hint": "选择发送角色和用于保存同步的邮箱。两个选项可以使用同一角色。旧的 ESI 角色需要重新连接一次以授权邮件访问。",
        "mail_sync_reconnect_short": "重新连接邮件权限",
        "mail_sync_title": "EVE Mail 同步",
        "mail_sync_select_characters": "请先连接并选择发送和接收的 ESI 角色。",
        "mail_sync_reconnect": "请通过 EVE SSO 重新连接 {name}，以授权新的邮件权限。",
        "mail_sync_busy": "已有 EVE Mail 同步正在进行。",
        "mail_sync_failed": "EVE Mail 同步失败：\n{error}",
        "mail_sync_cancelled": "EVE Mail 同步已取消。",
        "mail_sync_sending": "正在通过 EVE Mail 发送 {parts} 个分段…",
        "mail_sync_sent": "同步已成功保存到 {parts} 封 EVE Mail。",
        "mail_sync_loading": "正在接收角色的 EVE Mail 中查找同步…",
        "mail_sync_loaded": "同步已加载。导入：{imported}，替换：{replaced}，过期：{expired}，无时间：{undefined}。",
    },
}

for _language, _values in _V052_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_V052_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V052_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_V053_TRANSLATIONS = {
    "en": {
        "mail_sync_temporary_unavailable": "EVE ESI did not answer after three attempts. The sync mail is still stored and nothing was deleted. Wait a moment and try loading again.",
    },
    "pt-BR": {
        "mail_sync_temporary_unavailable": "A ESI do EVE não respondeu após três tentativas. O mail de sincronização continua salvo e nada foi apagado. Aguarde um momento e tente carregar novamente.",
    },
    "es": {
        "mail_sync_temporary_unavailable": "La ESI de EVE no respondió después de tres intentos. El correo de sincronización sigue guardado y no se eliminó nada. Espera un momento e intenta cargarlo de nuevo.",
    },
    "fr": {
        "mail_sync_temporary_unavailable": "L’ESI d’EVE n’a pas répondu après trois tentatives. Le courrier de synchronisation est toujours conservé et rien n’a été supprimé. Attendez un moment puis réessayez.",
    },
    "de": {
        "mail_sync_temporary_unavailable": "EVE ESI hat nach drei Versuchen nicht geantwortet. Die Synchronisierungs-Mail ist weiterhin gespeichert und nichts wurde gelöscht. Warte kurz und versuche das Laden erneut.",
    },
    "it": {
        "mail_sync_temporary_unavailable": "L’ESI di EVE non ha risposto dopo tre tentativi. Il messaggio di sincronizzazione è ancora salvato e non è stato eliminato nulla. Attendi un momento e riprova.",
    },
    "ru": {
        "mail_sync_temporary_unavailable": "EVE ESI не ответил после трёх попыток. Письмо синхронизации всё ещё сохранено, ничего не удалено. Подождите немного и повторите загрузку.",
    },
    "zh-CN": {
        "mail_sync_temporary_unavailable": "EVE ESI 在三次尝试后仍未响应。同步邮件仍然保留，未删除任何内容。请稍候再试。",
    },
}

for _language, _values in _V053_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_V053_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V053_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

def translate(language: str, key: str, **values: object) -> str:
    language_table = TRANSLATIONS.get(language, EN)
    template = language_table.get(key, EN.get(key, key))
    try:
        return template.format(**values)
    except (KeyError, ValueError):
        return template

_V060_TRANSLATIONS = {
    "en": {
        "tab_preview_multibox": "Preview Tool - Multibox",
        "preview_keep_pea_on_top": "Keep PEARL on top while configuring previews",
        "manual_type": "Escalation:",
        "manual_value": "Value:",
        "manual_duration": "Time remaining:",
        "manual_locations": "Locations:",
        "manual_locations_placeholder": "Example: GE-8JV HED-GP 4-07MU",
        "manual_value_placeholder": "150mi",
        "navigation_favorites_group": "Favorite locations",
        "navigation_favorite_placeholder": "Add a solar system, for example GE-8JV",
        "navigation_favorite_add": "Add",
        "navigation_favorite_remove": "Remove",
        "navigation_favorite_origin": "Use as origin",
        "navigation_favorite_destination": "Open route",
        "navigation_favorite_target": "Favorite · {system}",
        "fuel_pending_empty": "No pending fuel expense. Calculated routes and detected jumps can be reviewed here before entering the total investment.",
        "fuel_pending_summary": "Pending fuel: {events} event(s), {routes} unique route(s), {units} units, {cost}.",
        "fuel_queue_current": "Add current estimate",
        "fuel_commit_pending": "Add to expenses",
        "fuel_clear_pending": "Clear pending",
        "fuel_queued": "Fuel estimate added to pending expenses.",
        "fuel_already_queued": "This route or detected jump is already pending or recorded.",
        "fuel_committed": "Fuel expenses added: {count}.",
        "fuel_current_unavailable": "Calculate a route before adding its fuel estimate.",
    },
    "pt-BR": {
        "tab_preview_multibox": "Preview Tool - Multibox",
        "preview_keep_pea_on_top": "Manter o PEARL no topo ao configurar previews",
        "manual_type": "Escalation:",
        "manual_value": "Valor:",
        "manual_duration": "Tempo restante:",
        "manual_locations": "Locais:",
        "manual_locations_placeholder": "Exemplo: GE-8JV HED-GP 4-07MU",
        "manual_value_placeholder": "150mi",
        "navigation_favorites_group": "Locais favoritos",
        "navigation_favorite_placeholder": "Adicione um sistema, por exemplo GE-8JV",
        "navigation_favorite_add": "Adicionar",
        "navigation_favorite_remove": "Remover",
        "navigation_favorite_origin": "Usar como origem",
        "navigation_favorite_destination": "Abrir rota",
        "navigation_favorite_target": "Favorito · {system}",
        "fuel_pending_empty": "Nenhum gasto de combustível pendente. Rotas calculadas e saltos detectados podem ser revisados aqui antes de entrarem no investimento total.",
        "fuel_pending_summary": "Combustível pendente: {events} evento(s), {routes} rota(s) única(s), {units} unidades, {cost}.",
        "fuel_queue_current": "Adicionar estimativa atual",
        "fuel_commit_pending": "Adicionar aos gastos",
        "fuel_clear_pending": "Limpar pendentes",
        "fuel_queued": "Estimativa de combustível adicionada aos gastos pendentes.",
        "fuel_already_queued": "Esta rota ou salto detectado já está pendente ou registrado.",
        "fuel_committed": "Gastos de combustível adicionados: {count}.",
        "fuel_current_unavailable": "Calcule uma rota antes de adicionar a estimativa de combustível.",
    },
}

for _language, _values in _V060_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_V060_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V060_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_V062_TRANSLATIONS = {
    "en": {
        "preview_keep_pea_on_top": "Keep PEARL on top while the Preview Tool tab is open",
        "preview_intro": "Live multibox previews powered by Windows DWM. Right-drag a preview to move it; Ctrl + right-drag resizes it. Left-click activates the source window, Ctrl + left-click minimizes it.",
        "preview_refresh_sources": "Refresh sources",
        "preview_show_all": "Show all previews",
        "preview_hide_all": "Hide all previews",
        "preview_detected_clients": "Detected EVE clients and saved sources",
        "preview_offline_placeholder": "Add an offline character profile",
        "preview_add_character": "Add character",
        "preview_remove_source": "Remove saved source",
        "preview_column_preview": "Preview",
        "preview_column_character": "Character / source",
        "preview_column_window": "Window",
        "preview_column_hotkey": "Hotkey",
        "preview_column_crop": "Crop",
        "preview_column_actions": "Actions",
        "preview_other_windows": "Other windows (optional)",
        "preview_refresh_list": "Refresh list",
        "preview_add_selected_window": "Add selected window",
        "preview_selected_group": "Selected previews",
        "preview_none_selected": "No preview selected",
        "preview_multiple_selected": "{count} previews selected · editing all",
        "preview_selection_hint": "Use Ctrl or Shift in the table to change several previews at once.",
        "preview_enable": "Enable preview",
        "preview_show_name": "Show source name",
        "preview_show_location": "Show current system before name",
        "preview_lock_position": "Lock position",
        "preview_lock_size": "Lock size",
        "preview_display_scaling": "Display scaling:",
        "preview_scale_stretch": "Stretch to fill",
        "preview_scale_fit": "Fit without distortion",
        "preview_scale_fill": "Fill and crop edges",
        "preview_direct_hotkey": "Direct/shared hotkey:",
        "preview_custom_size": "Use custom size",
        "preview_width": "Width:",
        "preview_width_prefix": "W: ",
        "preview_height_prefix": "H: ",
        "preview_crop_zoom": "Crop zoom:",
        "preview_hover_zoom": "Hover enlargement:",
        "preview_custom_opacity": "Use custom opacity",
        "preview_normal_border": "Normal border:",
        "preview_add_border": "Add border",
        "preview_border_color_title": "Preview border color",
        "preview_active_border_title": "Active preview border",
        "preview_remove_border": "Remove border",
        "preview_full_client": "Full client",
        "preview_create_crop": "Create new crop",
        "preview_reset_crop": "Reset crop",
        "preview_favorite_crops": "Favorite crops",
        "preview_crop_name_placeholder": "Example: Drone window",
        "preview_save_selected_crop": "Save selected",
        "preview_save_all_crops": "Save all current crops",
        "preview_apply_selected_crop": "Apply to selected",
        "preview_apply_matching_crop": "Apply matching set",
        "preview_delete": "Delete",
        "preview_saved_crop_sets": "Saved crop sets:",
        "preview_name": "Name:",
        "preview_crop_favorite_hint": "A crop set can contain one source or personalized crops for every saved character. A one-source crop can be reused on any selected preview.",
        "preview_global_behavior": "Global preview behavior",
        "preview_top_mode": "Always on top mode:",
        "preview_top_off": "Off",
        "preview_top_always": "Always on top",
        "preview_top_active_client": "Only the active client's preview",
        "preview_top_eve_pea_active": "While any EVE client or PEARL is active",
        "preview_global_size": "Global size:",
        "preview_global_opacity": "Global opacity:",
        "preview_apply_size_all": "Apply size to all",
        "preview_apply_size_tip": "Clears every custom size override and applies only the global size.",
        "preview_apply_opacity_all": "Apply opacity to all",
        "preview_apply_opacity_tip": "Clears every custom opacity override and applies only the global opacity.",
        "preview_use_grid": "Use positioning grid",
        "preview_grid_size": "Grid size:",
        "preview_snap": "Magnetically snap preview edges",
        "preview_magnet_distance": "Magnet distance:",
        "preview_hide_login": "Hide character selection/login windows",
        "preview_hide_active": "Hide the preview of the active source",
        "preview_minimize_inactive": "Minimize inactive EVE clients",
        "preview_restore_selected": "Restore minimized source when selected",
        "preview_hotkeys_context": "Use hotkeys only while EVE, PEARL or a preview is active",
        "preview_cycle_custom": "Include custom windows in next/previous cycle",
        "preview_watchdog": "Low-impact recovery if a preview or DWM thumbnail disappears",
        "preview_active_border": "Border on active source",
        "preview_choose_active_border": "Choose active border color",
        "preview_hotkey_group": "Window switching hotkeys",
        "preview_next_source": "Next client/source:",
        "preview_previous_source": "Previous client/source:",
        "preview_last_source": "Last client/source:",
        "preview_toggle_all": "Show/hide all previews:",
        "preview_hotkey_hint": "The same direct hotkey may be assigned to several characters. Pressing it cycles only through currently open characters that share that hotkey.",
        "preview_hotkey_placeholder": "Click and press a key",
        "preview_hotkey_tooltip": "Click here, then press the desired hotkey. Delete or Backspace clears it.",
        "preview_layouts_group": "Favorite positions and layouts",
        "preview_layout_name_placeholder": "Example: Ratting 4 accounts",
        "preview_layout_include_crops": "Save each preview's personalized crop in this layout",
        "preview_save_layout": "Save current layout",
        "preview_apply": "Apply",
        "preview_saved_layouts": "Saved layouts:",
        "preview_platform_windows": "Preview Crop uses the native Windows DWM compositor. OCR is not required for the live display.",
        "preview_platform_non_windows": "Preview rendering and global hotkeys require Windows. The rest of PEARL remains available on other systems.",
        "preview_action_focus": "Focus",
        "preview_action_crop": "Crop",
        "preview_offline_saved": "Offline · saved profile",
        "preview_px_suffix": " px",
        "preview_add_source_title": "Add preview source",
        "preview_display_name": "Display name:",
        "preview_character_profile_title": "Character profile",
        "preview_close_before_remove": "Close these EVE clients before removing their saved profiles:",
        "preview_save_crop_title": "Save crop favorite",
        "preview_favorite_name_optional": "Favorite name (optional):",
        "preview_crop_select_and_name": "Select one or more previews and enter a name.",
        "preview_crop_enter_name": "Enter a name for this crop set.",
        "preview_crop_none_saved": "No personalized crop is currently saved.",
        "preview_crop_no_matching_source": "This crop set has no matching source. A multi-source set keeps personalized crops by source name.",
        "preview_crop_no_matching_profile": "This crop set has no matching saved character/source profile.",
        "preview_layout_enter_name": "Enter a name for this layout.",
        "preview_crop_title": "Preview Crop",
        "preview_crop_source_closed": "This source window is not currently open.",
        "preview_crop_window_title": "Preview Crop - {source}",
        "preview_crop_help": "Create a rectangle or resize it by its handles. Drag inside the rectangle to move it. Arrow keys move one pixel; Shift + arrows resize it. The image is live and the result at right shows the final mini display.",
        "preview_crop_preset": "Preset:",
        "preview_crop_apply_preset": "Apply preset",
        "preview_crop_result": "Live result preview",
        "preview_crop_result_help": "Drag the bottom-right corner to test different mini display sizes.",
        "preview_crop_image_unavailable": "Preview image unavailable",
        "preview_crop_result_unavailable": "Preview unavailable",
        "preview_crop_drag_hint": "Drag inside to move · drag handles to resize",
        "preview_crop_preset_full_client": "Full client",
        "preview_crop_preset_top_left": "Top left",
        "preview_crop_preset_top_right": "Top right",
        "preview_crop_preset_bottom_left": "Bottom left",
        "preview_crop_preset_bottom_right": "Bottom right",
        "preview_crop_preset_top_strip": "Top strip",
        "preview_crop_preset_bottom_strip": "Bottom strip",
        "preview_crop_preset_left_side": "Left side",
        "preview_crop_preset_right_side": "Right side",
        "preview_crop_preset_center": "Center",
        "navigation_temporary_destination": "Temporary A → B destination:",
        "navigation_temporary_placeholder": "Enter a destination system; it will not be added to escalation routes",
        "navigation_calculate_temporary": "Calculate A → B route",
        "navigation_temporary_required": "Enter a temporary destination system first.",
        "navigation_unknown_system": "Unknown solar system: {system}",
        "navigation_favorite_destination": "Use as temporary destination",
    },
    "pt-BR": {
        "preview_keep_pea_on_top": "Manter o PEARL no topo enquanto a aba Preview Tool estiver aberta",
        "preview_intro": "Previews multibox ao vivo pelo DWM do Windows. Arraste com o botão direito para mover; Ctrl + botão direito redimensiona. Clique esquerdo ativa a janela e Ctrl + clique esquerdo minimiza.",
        "preview_refresh_sources": "Atualizar fontes",
        "preview_show_all": "Mostrar todos os previews",
        "preview_hide_all": "Ocultar todos os previews",
        "preview_detected_clients": "Clientes EVE e fontes salvas",
        "preview_offline_placeholder": "Adicionar perfil de personagem offline",
        "preview_add_character": "Adicionar personagem",
        "preview_remove_source": "Remover fonte salva",
        "preview_column_preview": "Preview",
        "preview_column_character": "Personagem / fonte",
        "preview_column_window": "Janela",
        "preview_column_hotkey": "Atalho",
        "preview_column_crop": "Corte",
        "preview_column_actions": "Ações",
        "preview_other_windows": "Outras janelas (opcional)",
        "preview_refresh_list": "Atualizar lista",
        "preview_add_selected_window": "Adicionar janela selecionada",
        "preview_selected_group": "Previews selecionados",
        "preview_none_selected": "Nenhum preview selecionado",
        "preview_multiple_selected": "{count} previews selecionados · editando todos",
        "preview_selection_hint": "Use Ctrl ou Shift na tabela para alterar vários previews de uma vez.",
        "preview_enable": "Ativar preview",
        "preview_show_name": "Mostrar nome da fonte",
        "preview_show_location": "Mostrar sistema atual antes do nome",
        "preview_lock_position": "Travar posição",
        "preview_lock_size": "Travar tamanho",
        "preview_display_scaling": "Ajuste da imagem:",
        "preview_scale_stretch": "Esticar para preencher",
        "preview_scale_fit": "Encaixar sem distorcer",
        "preview_scale_fill": "Preencher cortando bordas",
        "preview_direct_hotkey": "Atalho direto/compartilhado:",
        "preview_custom_size": "Usar tamanho personalizado",
        "preview_width": "Largura:",
        "preview_width_prefix": "L: ",
        "preview_height_prefix": "A: ",
        "preview_crop_zoom": "Zoom do corte:",
        "preview_hover_zoom": "Ampliação ao passar o mouse:",
        "preview_custom_opacity": "Usar opacidade personalizada",
        "preview_normal_border": "Borda normal:",
        "preview_add_border": "Adicionar borda",
        "preview_border_color_title": "Cor da borda do preview",
        "preview_active_border_title": "Borda do preview ativo",
        "preview_remove_border": "Remover borda",
        "preview_full_client": "Cliente completo",
        "preview_create_crop": "Criar novo corte",
        "preview_reset_crop": "Redefinir corte",
        "preview_favorite_crops": "Cortes favoritos",
        "preview_crop_name_placeholder": "Exemplo: Janela de drones",
        "preview_save_selected_crop": "Salvar selecionados",
        "preview_save_all_crops": "Salvar todos os cortes atuais",
        "preview_apply_selected_crop": "Aplicar aos selecionados",
        "preview_apply_matching_crop": "Aplicar conjunto correspondente",
        "preview_delete": "Excluir",
        "preview_saved_crop_sets": "Conjuntos salvos:",
        "preview_name": "Nome:",
        "preview_crop_favorite_hint": "Um conjunto pode conter uma única fonte ou cortes personalizados para cada personagem salvo. Um corte de uma única fonte pode ser reutilizado em qualquer preview selecionado.",
        "preview_global_behavior": "Comportamento global dos previews",
        "preview_top_mode": "Modo sempre no topo:",
        "preview_top_off": "Desativado",
        "preview_top_always": "Sempre no topo",
        "preview_top_active_client": "Somente o preview do cliente ativo",
        "preview_top_eve_pea_active": "Enquanto qualquer cliente EVE ou o PEARL estiver ativo",
        "preview_global_size": "Tamanho global:",
        "preview_global_opacity": "Opacidade global:",
        "preview_apply_size_all": "Aplicar tamanho a todos",
        "preview_apply_size_tip": "Remove todos os tamanhos personalizados e aplica apenas o tamanho global.",
        "preview_apply_opacity_all": "Aplicar opacidade a todos",
        "preview_apply_opacity_tip": "Remove todas as opacidades personalizadas e aplica apenas a opacidade global.",
        "preview_use_grid": "Usar grade de posicionamento",
        "preview_grid_size": "Tamanho da grade:",
        "preview_snap": "Unir magneticamente as bordas dos previews",
        "preview_magnet_distance": "Distância do ímã:",
        "preview_hide_login": "Ocultar janelas de seleção/login",
        "preview_hide_active": "Ocultar o preview da fonte ativa",
        "preview_minimize_inactive": "Minimizar clientes EVE inativos",
        "preview_restore_selected": "Restaurar fonte minimizada ao selecionar",
        "preview_hotkeys_context": "Usar atalhos apenas enquanto EVE, PEARL ou um preview estiver ativo",
        "preview_cycle_custom": "Incluir outras janelas no ciclo próxima/anterior",
        "preview_watchdog": "Recuperação leve caso um preview ou miniatura DWM desapareça",
        "preview_active_border": "Borda na fonte ativa",
        "preview_choose_active_border": "Escolher cor da borda ativa",
        "preview_hotkey_group": "Atalhos de troca de janela",
        "preview_next_source": "Próximo cliente/fonte:",
        "preview_previous_source": "Cliente/fonte anterior:",
        "preview_last_source": "Último cliente/fonte:",
        "preview_toggle_all": "Mostrar/ocultar todos os previews:",
        "preview_hotkey_hint": "O mesmo atalho direto pode ser atribuído a vários personagens. Ao pressioná-lo, o PEARL alterna apenas entre os personagens abertos que compartilham esse atalho.",
        "preview_hotkey_placeholder": "Clique e pressione uma tecla",
        "preview_hotkey_tooltip": "Clique aqui e pressione o atalho desejado. Delete ou Backspace limpa o campo.",
        "preview_layouts_group": "Posições e layouts favoritos",
        "preview_layout_name_placeholder": "Exemplo: Ratting com 4 contas",
        "preview_layout_include_crops": "Salvar neste layout o corte personalizado de cada preview",
        "preview_save_layout": "Salvar layout atual",
        "preview_apply": "Aplicar",
        "preview_saved_layouts": "Layouts salvos:",
        "preview_platform_windows": "O Preview Crop usa o compositor DWM nativo do Windows. OCR não é necessário para a imagem ao vivo.",
        "preview_platform_non_windows": "A renderização de previews e os atalhos globais exigem Windows. O restante do PEARL continua disponível em outros sistemas.",
        "preview_action_focus": "Foco",
        "preview_action_crop": "Corte",
        "preview_offline_saved": "Offline · perfil salvo",
        "preview_px_suffix": " px",
        "preview_add_source_title": "Adicionar fonte de preview",
        "preview_display_name": "Nome exibido:",
        "preview_character_profile_title": "Perfil do personagem",
        "preview_close_before_remove": "Feche estes clientes EVE antes de remover seus perfis salvos:",
        "preview_save_crop_title": "Salvar corte favorito",
        "preview_favorite_name_optional": "Nome do favorito (opcional):",
        "preview_crop_select_and_name": "Selecione um ou mais previews e informe um nome.",
        "preview_crop_enter_name": "Informe um nome para este conjunto de cortes.",
        "preview_crop_none_saved": "Nenhum corte personalizado está salvo no momento.",
        "preview_crop_no_matching_source": "Este conjunto não possui uma fonte correspondente. Conjuntos com várias fontes mantêm os cortes personalizados pelo nome da fonte.",
        "preview_crop_no_matching_profile": "Este conjunto não possui um perfil de personagem ou fonte salvo correspondente.",
        "preview_layout_enter_name": "Informe um nome para este layout.",
        "preview_crop_title": "Preview Crop",
        "preview_crop_source_closed": "A janela desta fonte não está aberta no momento.",
        "preview_crop_window_title": "Preview Crop - {source}",
        "preview_crop_help": "Crie um retângulo ou redimensione pelas alças. Arraste dentro dele para mover. As setas movem um pixel e Shift + setas redimensiona. A imagem é ao vivo e o resultado à direita mostra como ficará a miniatura.",
        "preview_crop_preset": "Predefinição:",
        "preview_crop_apply_preset": "Aplicar predefinição",
        "preview_crop_result": "Prévia ao vivo do resultado",
        "preview_crop_result_help": "Arraste o canto inferior direito para testar diferentes tamanhos da miniatura.",
        "preview_crop_image_unavailable": "Imagem do preview indisponível",
        "preview_crop_result_unavailable": "Preview indisponível",
        "preview_crop_drag_hint": "Arraste dentro para mover · arraste as alças para redimensionar",
        "preview_crop_preset_full_client": "Cliente completo",
        "preview_crop_preset_top_left": "Superior esquerdo",
        "preview_crop_preset_top_right": "Superior direito",
        "preview_crop_preset_bottom_left": "Inferior esquerdo",
        "preview_crop_preset_bottom_right": "Inferior direito",
        "preview_crop_preset_top_strip": "Faixa superior",
        "preview_crop_preset_bottom_strip": "Faixa inferior",
        "preview_crop_preset_left_side": "Lado esquerdo",
        "preview_crop_preset_right_side": "Lado direito",
        "preview_crop_preset_center": "Centro",
        "navigation_temporary_destination": "Destino temporário A → B:",
        "navigation_temporary_placeholder": "Digite um sistema de destino; ele não será adicionado às rotas de escalation",
        "navigation_calculate_temporary": "Calcular rota A → B",
        "navigation_temporary_required": "Digite primeiro um sistema de destino temporário.",
        "navigation_unknown_system": "Sistema solar desconhecido: {system}",
        "navigation_favorite_destination": "Usar como destino temporário",
    },
}

for _language, _values in _V062_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_V062_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V062_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_V063_TRANSLATIONS = {
    "en": {
        "temporary_fuel_result": "Temporary route {origin} → {destination}: {units} {isotope}, estimated cost {cost}.",
        "temporary_fuel_add_expenses": "Add temporary fuel to expenses",
        "temporary_fuel_added": "Temporary route fuel was added to total expenses.",
        "fuel_pending_empty": "No pending fuel estimate. Manually calculated route estimates can be reviewed here; ESI-confirmed jumps are recorded automatically.",
    },
    "pt-BR": {
        "temporary_fuel_result": "Rota temporária {origin} → {destination}: {units} {isotope}, custo estimado de {cost}.",
        "temporary_fuel_add_expenses": "Adicionar combustível temporário aos gastos",
        "temporary_fuel_added": "O combustível da rota temporária foi adicionado aos gastos totais.",
        "fuel_pending_empty": "Nenhuma estimativa de combustível pendente. Estimativas calculadas manualmente podem ser revisadas aqui; saltos confirmados pela ESI entram automaticamente nos gastos.",
    },
    "es": {
        "temporary_fuel_result": "Ruta temporal {origin} → {destination}: {units} {isotope}, coste estimado {cost}.",
        "temporary_fuel_add_expenses": "Añadir combustible temporal a los gastos",
        "temporary_fuel_added": "El combustible de la ruta temporal se añadió a los gastos totales.",
        "fuel_pending_empty": "No hay estimaciones de combustible pendientes. Las rutas calculadas manualmente pueden revisarse aquí; los saltos confirmados por ESI se registran automáticamente.",
    },
    "fr": {
        "temporary_fuel_result": "Route temporaire {origin} → {destination} : {units} {isotope}, coût estimé {cost}.",
        "temporary_fuel_add_expenses": "Ajouter le carburant temporaire aux dépenses",
        "temporary_fuel_added": "Le carburant de la route temporaire a été ajouté aux dépenses totales.",
        "fuel_pending_empty": "Aucune estimation de carburant en attente. Les routes calculées manuellement peuvent être vérifiées ici ; les sauts confirmés par l’ESI sont enregistrés automatiquement.",
    },
    "de": {
        "temporary_fuel_result": "Temporäre Route {origin} → {destination}: {units} {isotope}, geschätzte Kosten {cost}.",
        "temporary_fuel_add_expenses": "Temporären Treibstoff zu Ausgaben hinzufügen",
        "temporary_fuel_added": "Der Treibstoff der temporären Route wurde zu den Gesamtausgaben hinzugefügt.",
        "fuel_pending_empty": "Keine ausstehende Treibstoffschätzung. Manuell berechnete Routen können hier geprüft werden; von ESI bestätigte Sprünge werden automatisch verbucht.",
    },
    "it": {
        "temporary_fuel_result": "Rotta temporanea {origin} → {destination}: {units} {isotope}, costo stimato {cost}.",
        "temporary_fuel_add_expenses": "Aggiungi il carburante temporaneo alle spese",
        "temporary_fuel_added": "Il carburante della rotta temporanea è stato aggiunto alle spese totali.",
        "fuel_pending_empty": "Nessuna stima di carburante in sospeso. Le rotte calcolate manualmente possono essere verificate qui; i salti confermati da ESI vengono registrati automaticamente.",
    },
    "ru": {
        "temporary_fuel_result": "Временный маршрут {origin} → {destination}: {units} {isotope}, примерная стоимость {cost}.",
        "temporary_fuel_add_expenses": "Добавить топливо временного маршрута в расходы",
        "temporary_fuel_added": "Топливо временного маршрута добавлено к общим расходам.",
        "fuel_pending_empty": "Нет ожидающих оценок топлива. Рассчитанные вручную маршруты можно проверить здесь; подтверждённые ESI прыжки записываются автоматически.",
    },
    "zh-CN": {
        "temporary_fuel_result": "临时路线 {origin} → {destination}：{units} 单位 {isotope}，预计成本 {cost}。",
        "temporary_fuel_add_expenses": "将临时路线燃料加入支出",
        "temporary_fuel_added": "临时路线燃料已加入总支出。",
        "fuel_pending_empty": "没有待处理的燃料估算。手动计算的路线可在此审核；ESI 确认的跳跃会自动记入支出。",
    },
}

for _language, _values in _V063_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_V063_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _V063_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_MAP_TRANSLATIONS = {
    "en": {
        "tab_pearl_map": "Interactive Map",
        "map_region": "Map:",
        "map_search_placeholder": "Search solar system...",
        "map_search": "Find",
        "map_fit": "Fit map",
        "map_refresh": "Refresh",
        "map_refresh_tooltip": "Refresh ESI character locations, Pharolux, Ansiblex and map layers.",
        "map_layers": "Map layers",
        "map_layer_gates": "Stargate connections",
        "map_layer_labels": "System and region names",
        "map_layer_security": "Security colors",
        "map_layer_characters": "Connected characters",
        "map_layer_escalations": "My escalations",
        "map_layer_route": "Current route",
        "map_layer_intel": "Recent intel / alerts",
        "map_layer_danger": "Danger zone by jumps",
        "map_layer_jump_range": "Black Ops jump range",
        "map_range_tools": "Range and danger tools",
        "map_selected_system_origin": "Selected system",
        "map_danger_prefix": "Danger: ",
        "map_jumps_suffix": " jumps",
        "map_jump_range_prefix": "Range: ",
        "map_selected_system": "Selected system",
        "map_none_selected": "No system selected",
        "map_select_hint": "Click a system to inspect it. Double-click to calculate a temporary route.",
        "map_set_origin": "Use as route origin",
        "map_calculate_temporary": "Calculate temporary route",
        "map_set_esi_destination": "Set destination in EVE",
        "map_add_escalation_monitor": "Add point to escalation monitoring",
        "map_remove_escalation_monitor": "Remove point from escalation monitoring",
        "map_escalation_monitor_added": "{system} was added to escalation monitoring.",
        "map_escalation_monitor_removed": "{system} was removed from escalation monitoring.",
        "map_add_favorite": "Add to favorite locations",
        "map_select_escalation": "Select escalation here",
        "map_system_not_found": "Solar system not found: {system}",
        "map_universe_status": "Universe overview: {regions} regions and {systems} systems.",
        "map_no_layout": "No visual layout is available for {region}.",
        "map_region_status": "{region}: {systems} systems · {characters} connected characters · {escalations} active escalations.",
        "map_characters_here": "Characters: {names}",
        "map_escalations_here": "Active escalations: {count}",
        "map_selected_details": "Region: {region}\nSecurity: {security}\nConstellation: {constellation}",
        "map_selected_characters": "Characters here: {names}",
        "map_selected_escalations": "Active escalations here: {count}",
        "map_origin_updated": "Route origin changed to {system}.",
        "map_favorite_added": "{system} was added to favorite locations.",
        "map_no_escalation": "No active escalation was found in {system}.",
    },
    "pt-BR": {
        "tab_pearl_map": "Mapa Interativo",
        "map_region": "Mapa:",
        "map_search_placeholder": "Pesquisar sistema solar...",
        "map_search": "Localizar",
        "map_fit": "Enquadrar mapa",
        "map_refresh": "Atualizar",
        "map_refresh_tooltip": "Atualiza posições ESI, Pharolux, Ansiblex e as camadas do mapa.",
        "map_layers": "Camadas do mapa",
        "map_layer_gates": "Conexões por stargates",
        "map_layer_labels": "Nomes dos sistemas e regiões",
        "map_layer_security": "Cores de segurança",
        "map_layer_characters": "Personagens conectados",
        "map_layer_escalations": "Minhas escalations",
        "map_layer_route": "Rota atual",
        "map_layer_intel": "Intel e alertas recentes",
        "map_layer_danger": "Danger Zone por jumps",
        "map_layer_jump_range": "Alcance de salto da Black Ops",
        "map_range_tools": "Alcance e Danger Zone",
        "map_selected_system_origin": "Sistema selecionado",
        "map_danger_prefix": "Perigo: ",
        "map_jumps_suffix": " jumps",
        "map_jump_range_prefix": "Alcance: ",
        "map_selected_system": "Sistema selecionado",
        "map_none_selected": "Nenhum sistema selecionado",
        "map_select_hint": "Clique em um sistema para inspecioná-lo. Clique duas vezes para calcular uma rota temporária.",
        "map_set_origin": "Usar como origem da rota",
        "map_calculate_temporary": "Calcular rota temporária",
        "map_set_esi_destination": "Definir destino no EVE",
        "map_add_escalation_monitor": "Adicionar ponto ao monitoramento de escalations",
        "map_remove_escalation_monitor": "Remover ponto do monitoramento de escalations",
        "map_escalation_monitor_added": "{system} foi adicionado ao monitoramento de escalations.",
        "map_escalation_monitor_removed": "{system} foi removido do monitoramento de escalations.",
        "map_add_favorite": "Adicionar aos locais favoritos",
        "map_select_escalation": "Selecionar escalation neste local",
        "map_system_not_found": "Sistema solar não encontrado: {system}",
        "map_universe_status": "Visão do universo: {regions} regiões e {systems} sistemas.",
        "map_no_layout": "Não há layout visual disponível para {region}.",
        "map_region_status": "{region}: {systems} sistemas · {characters} personagens conectados · {escalations} escalations ativas.",
        "map_characters_here": "Personagens: {names}",
        "map_escalations_here": "Escalations ativas: {count}",
        "map_selected_details": "Região: {region}\nSegurança: {security}\nConstelação: {constellation}",
        "map_selected_characters": "Personagens aqui: {names}",
        "map_selected_escalations": "Escalations ativas aqui: {count}",
        "map_origin_updated": "A origem da rota foi alterada para {system}.",
        "map_favorite_added": "{system} foi adicionado aos locais favoritos.",
        "map_no_escalation": "Nenhuma escalation ativa foi encontrada em {system}.",
    },
    "es": {
        "tab_pearl_map": "Mapa interactivo", "map_region": "Mapa:", "map_search_placeholder": "Buscar sistema solar...", "map_search": "Buscar", "map_fit": "Ajustar mapa", "map_refresh": "Actualizar", "map_layers": "Capas del mapa", "map_layer_gates": "Conexiones por stargates", "map_layer_labels": "Nombres de sistemas y regiones", "map_layer_security": "Colores de seguridad", "map_layer_characters": "Personajes conectados", "map_layer_escalations": "Mis escalations", "map_layer_route": "Ruta actual", "map_layer_intel": "Intel y alertas recientes", "map_layer_danger": "Zona de peligro por saltos", "map_layer_jump_range": "Alcance de salto Black Ops", "map_range_tools": "Alcance y peligro", "map_selected_system_origin": "Sistema seleccionado", "map_danger_prefix": "Peligro: ", "map_jumps_suffix": " saltos", "map_jump_range_prefix": "Alcance: ", "map_selected_system": "Sistema seleccionado", "map_none_selected": "Ningún sistema seleccionado", "map_select_hint": "Haz clic para inspeccionar. Doble clic para calcular una ruta temporal.", "map_set_origin": "Usar como origen", "map_calculate_temporary": "Calcular ruta temporal", "map_set_esi_destination": "Definir destino en EVE", "map_add_favorite": "Añadir a favoritos", "map_select_escalation": "Seleccionar escalation aquí", "map_system_not_found": "Sistema no encontrado: {system}", "map_universe_status": "Universo: {regions} regiones y {systems} sistemas.", "map_no_layout": "No hay diseño visual para {region}.", "map_region_status": "{region}: {systems} sistemas · {characters} personajes · {escalations} escalations.", "map_characters_here": "Personajes: {names}", "map_escalations_here": "Escalations activas: {count}", "map_selected_details": "Región: {region}\nSeguridad: {security}\nConstelación: {constellation}", "map_selected_characters": "Personajes aquí: {names}", "map_selected_escalations": "Escalations activas aquí: {count}", "map_origin_updated": "Origen cambiado a {system}.", "map_favorite_added": "{system} añadido a favoritos.", "map_no_escalation": "No hay escalation activa en {system}."
    },
    "fr": {
        "tab_pearl_map": "Carte interactive", "map_region": "Carte :", "map_search_placeholder": "Rechercher un système...", "map_search": "Trouver", "map_fit": "Ajuster", "map_refresh": "Actualiser", "map_layers": "Couches de carte", "map_layer_gates": "Connexions stargates", "map_layer_labels": "Noms des systèmes et régions", "map_layer_security": "Couleurs de sécurité", "map_layer_characters": "Personnages connectés", "map_layer_escalations": "Mes escalations", "map_layer_route": "Route actuelle", "map_layer_intel": "Intel et alertes récentes", "map_layer_danger": "Zone de danger par sauts", "map_layer_jump_range": "Portée Black Ops", "map_range_tools": "Portée et danger", "map_selected_system_origin": "Système sélectionné", "map_danger_prefix": "Danger : ", "map_jumps_suffix": " sauts", "map_jump_range_prefix": "Portée : ", "map_selected_system": "Système sélectionné", "map_none_selected": "Aucun système sélectionné", "map_select_hint": "Cliquez pour inspecter. Double-cliquez pour calculer une route temporaire.", "map_set_origin": "Utiliser comme origine", "map_calculate_temporary": "Calculer une route temporaire", "map_set_esi_destination": "Définir la destination dans EVE", "map_add_favorite": "Ajouter aux favoris", "map_select_escalation": "Sélectionner l’escalation ici", "map_system_not_found": "Système introuvable : {system}", "map_universe_status": "Univers : {regions} régions et {systems} systèmes.", "map_no_layout": "Aucune disposition pour {region}.", "map_region_status": "{region} : {systems} systèmes · {characters} personnages · {escalations} escalations.", "map_characters_here": "Personnages : {names}", "map_escalations_here": "Escalations actives : {count}", "map_selected_details": "Région : {region}\nSécurité : {security}\nConstellation : {constellation}", "map_selected_characters": "Personnages ici : {names}", "map_selected_escalations": "Escalations actives ici : {count}", "map_origin_updated": "Origine changée vers {system}.", "map_favorite_added": "{system} ajouté aux favoris.", "map_no_escalation": "Aucune escalation active dans {system}."
    },
    "de": {
        "tab_pearl_map": "Interaktive Karte", "map_region": "Karte:", "map_search_placeholder": "Sonnensystem suchen...", "map_search": "Suchen", "map_fit": "Karte einpassen", "map_refresh": "Aktualisieren", "map_layers": "Kartenebenen", "map_layer_gates": "Stargate-Verbindungen", "map_layer_labels": "System- und Regionsnamen", "map_layer_security": "Sicherheitsfarben", "map_layer_characters": "Verbundene Charaktere", "map_layer_escalations": "Meine Escalations", "map_layer_route": "Aktuelle Route", "map_layer_intel": "Aktuelle Intel-Warnungen", "map_layer_danger": "Gefahrenzone nach Sprüngen", "map_layer_jump_range": "Black-Ops-Sprungreichweite", "map_range_tools": "Reichweite und Gefahr", "map_selected_system_origin": "Ausgewähltes System", "map_danger_prefix": "Gefahr: ", "map_jumps_suffix": " Sprünge", "map_jump_range_prefix": "Reichweite: ", "map_selected_system": "Ausgewähltes System", "map_none_selected": "Kein System ausgewählt", "map_select_hint": "Klicken zum Prüfen. Doppelklick berechnet eine temporäre Route.", "map_set_origin": "Als Ursprung verwenden", "map_calculate_temporary": "Temporäre Route berechnen", "map_set_esi_destination": "Ziel in EVE setzen", "map_add_favorite": "Zu Favoriten hinzufügen", "map_select_escalation": "Escalation hier auswählen", "map_system_not_found": "System nicht gefunden: {system}", "map_universe_status": "Universum: {regions} Regionen und {systems} Systeme.", "map_no_layout": "Kein Layout für {region}.", "map_region_status": "{region}: {systems} Systeme · {characters} Charaktere · {escalations} Escalations.", "map_characters_here": "Charaktere: {names}", "map_escalations_here": "Aktive Escalations: {count}", "map_selected_details": "Region: {region}\nSicherheit: {security}\nKonstellation: {constellation}", "map_selected_characters": "Charaktere hier: {names}", "map_selected_escalations": "Aktive Escalations hier: {count}", "map_origin_updated": "Ursprung auf {system} geändert.", "map_favorite_added": "{system} wurde favorisiert.", "map_no_escalation": "Keine aktive Escalation in {system}."
    },
    "it": {
        "tab_pearl_map": "Mappa interattiva", "map_region": "Mappa:", "map_search_placeholder": "Cerca sistema solare...", "map_search": "Trova", "map_fit": "Adatta mappa", "map_refresh": "Aggiorna", "map_layers": "Livelli mappa", "map_layer_gates": "Connessioni stargate", "map_layer_labels": "Nomi di sistemi e regioni", "map_layer_security": "Colori di sicurezza", "map_layer_characters": "Personaggi connessi", "map_layer_escalations": "Le mie escalation", "map_layer_route": "Rotta corrente", "map_layer_intel": "Intel e avvisi recenti", "map_layer_danger": "Zona di pericolo per salti", "map_layer_jump_range": "Portata Black Ops", "map_range_tools": "Portata e pericolo", "map_selected_system_origin": "Sistema selezionato", "map_danger_prefix": "Pericolo: ", "map_jumps_suffix": " salti", "map_jump_range_prefix": "Portata: ", "map_selected_system": "Sistema selezionato", "map_none_selected": "Nessun sistema selezionato", "map_select_hint": "Clicca per esaminare. Doppio clic per una rotta temporanea.", "map_set_origin": "Usa come origine", "map_calculate_temporary": "Calcola rotta temporanea", "map_set_esi_destination": "Imposta destinazione in EVE", "map_add_favorite": "Aggiungi ai preferiti", "map_select_escalation": "Seleziona escalation qui", "map_system_not_found": "Sistema non trovato: {system}", "map_universe_status": "Universo: {regions} regioni e {systems} sistemi.", "map_no_layout": "Nessun layout per {region}.", "map_region_status": "{region}: {systems} sistemi · {characters} personaggi · {escalations} escalation.", "map_characters_here": "Personaggi: {names}", "map_escalations_here": "Escalation attive: {count}", "map_selected_details": "Regione: {region}\nSicurezza: {security}\nCostellazione: {constellation}", "map_selected_characters": "Personaggi qui: {names}", "map_selected_escalations": "Escalation attive qui: {count}", "map_origin_updated": "Origine cambiata in {system}.", "map_favorite_added": "{system} aggiunto ai preferiti.", "map_no_escalation": "Nessuna escalation attiva in {system}."
    },
    "ru": {
        "tab_pearl_map": "Интерактивная карта", "map_region": "Карта:", "map_search_placeholder": "Поиск системы...", "map_search": "Найти", "map_fit": "Вписать карту", "map_refresh": "Обновить", "map_layers": "Слои карты", "map_layer_gates": "Связи врат", "map_layer_labels": "Названия систем и регионов", "map_layer_security": "Цвета безопасности", "map_layer_characters": "Подключённые персонажи", "map_layer_escalations": "Мои эскалации", "map_layer_route": "Текущий маршрут", "map_layer_intel": "Свежие разведданные", "map_layer_danger": "Опасная зона по прыжкам", "map_layer_jump_range": "Дальность Black Ops", "map_range_tools": "Дальность и опасность", "map_selected_system_origin": "Выбранная система", "map_danger_prefix": "Опасность: ", "map_jumps_suffix": " прыжков", "map_jump_range_prefix": "Дальность: ", "map_selected_system": "Выбранная система", "map_none_selected": "Система не выбрана", "map_select_hint": "Щёлкните для просмотра. Двойной щелчок рассчитает временный маршрут.", "map_set_origin": "Использовать как начало", "map_calculate_temporary": "Рассчитать временный маршрут", "map_set_esi_destination": "Задать пункт назначения в EVE", "map_add_favorite": "Добавить в избранное", "map_select_escalation": "Выбрать эскалацию здесь", "map_system_not_found": "Система не найдена: {system}", "map_universe_status": "Вселенная: {regions} регионов и {systems} систем.", "map_no_layout": "Нет схемы для {region}.", "map_region_status": "{region}: {systems} систем · {characters} персонажей · {escalations} эскалаций.", "map_characters_here": "Персонажи: {names}", "map_escalations_here": "Активные эскалации: {count}", "map_selected_details": "Регион: {region}\nБезопасность: {security}\nСозвездие: {constellation}", "map_selected_characters": "Персонажи здесь: {names}", "map_selected_escalations": "Активные эскалации здесь: {count}", "map_origin_updated": "Начало маршрута: {system}.", "map_favorite_added": "{system} добавлена в избранное.", "map_no_escalation": "В {system} нет активной эскалации."
    },
    "zh-CN": {
        "tab_pearl_map": "交互地图", "map_region": "地图：", "map_search_placeholder": "搜索星系...", "map_search": "查找", "map_fit": "适应地图", "map_refresh": "刷新", "map_layers": "地图图层", "map_layer_gates": "星门连接", "map_layer_labels": "星系和区域名称", "map_layer_security": "安全等级颜色", "map_layer_characters": "已连接角色", "map_layer_escalations": "我的远征", "map_layer_route": "当前路线", "map_layer_intel": "近期情报和警报", "map_layer_danger": "按跳数计算危险区", "map_layer_jump_range": "黑隐特勤舰跳跃范围", "map_range_tools": "范围和危险区", "map_selected_system_origin": "已选星系", "map_danger_prefix": "危险：", "map_jumps_suffix": " 跳", "map_jump_range_prefix": "范围：", "map_selected_system": "已选星系", "map_none_selected": "未选择星系", "map_select_hint": "单击查看，双击计算临时路线。", "map_set_origin": "设为路线起点", "map_calculate_temporary": "计算临时路线", "map_set_esi_destination": "在 EVE 中设置目的地", "map_add_favorite": "添加到收藏地点", "map_select_escalation": "选择此处远征", "map_system_not_found": "未找到星系：{system}", "map_universe_status": "宇宙概览：{regions} 个区域，{systems} 个星系。", "map_no_layout": "{region} 没有可用布局。", "map_region_status": "{region}：{systems} 个星系 · {characters} 个角色 · {escalations} 个远征。", "map_characters_here": "角色：{names}", "map_escalations_here": "活跃远征：{count}", "map_selected_details": "区域：{region}\n安全等级：{security}\n星座：{constellation}", "map_selected_characters": "此处角色：{names}", "map_selected_escalations": "此处活跃远征：{count}", "map_origin_updated": "路线起点已改为 {system}。", "map_favorite_added": "{system} 已加入收藏。", "map_no_escalation": "{system} 没有活跃远征。"
    },
}

for _language, _values in _PEARL_MAP_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_MAP_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_MAP_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_MAP_EXTRA = {
    "en": {"map_universe": "Universe", "map_follow_active": "Follow the active EVE client"},
    "pt-BR": {"map_universe": "Universo", "map_follow_active": "Seguir o cliente EVE ativo"},
    "es": {"map_universe": "Universo", "map_follow_active": "Seguir el cliente EVE activo"},
    "fr": {"map_universe": "Univers", "map_follow_active": "Suivre le client EVE actif"},
    "de": {"map_universe": "Universum", "map_follow_active": "Aktivem EVE-Client folgen"},
    "it": {"map_universe": "Universo", "map_follow_active": "Segui il client EVE attivo"},
    "ru": {"map_universe": "Вселенная", "map_follow_active": "Следовать за активным клиентом EVE"},
    "zh-CN": {"map_universe": "宇宙", "map_follow_active": "跟随当前 EVE 客户端"},
}
for _language, _values in _PEARL_MAP_EXTRA.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_MAP_EXTRA["en"])

_PEARL_011_TRANSLATIONS = {
    "en": {
        "tab_market_monitoring": "Market Monitoring",
        "tab_intel_monitoring": "Intel & Danger",
        "intel_info": "Intel monitoring is independent from 10/10 market monitoring. It reads only the intel channels selected below and alerts when a report reaches the Danger Zone of a selected character, or when an Always Trigger marker is found.",
        "intel_channels_group": "Intel chat channels",
        "intel_channel_patterns": "Name filters:",
        "intel_danger_group": "Danger Zone characters",
        "intel_danger_jumps": "Range in jumps:",
        "intel_characters_hint": "Select every connected character whose surrounding systems should trigger danger alerts.",
        "intel_rules_group": "Intel message rules",
        "intel_triggers": "Triggers\n(empty = any system report)",
        "intel_clear_markers": "Clear / CLR",
        "intel_ignore_markers": "Ignore",
        "intel_always_triggers": "Always Trigger\n(even outside danger)",
        "intel_sound": "Intel alert sound:",
        "intel_apply": "Save Intel Settings",
        "intel_settings_saved": "Intel and Danger settings saved.",
        "intel_history": "Intel history",
        "intel_clear_history": "Clear intel history",
        "intel_history_time": "Time", "intel_history_channel": "Channel", "intel_history_author": "Author",
        "intel_history_systems": "Systems", "intel_history_state": "State", "intel_history_message": "Message",
        "intel_state_intel": "Intel", "intel_state_alert": "DANGER", "intel_state_clear": "Clear",
        "intel_alert_title": "PEARL Intel Danger",
        "intel_alert_distance": "{systems}: {jumps} jumps from {characters}",
        "intel_alert_always": "Always Trigger: {systems}",
        "intel_alert_status": "INTEL ALERT: {detail}",
        "intel_unknown_system": "unknown system",
        "map_calibration_toggle": "Calibration",
        "map_calibration_title": "Temporary visual calibration",
        "map_cal_system_radius": "System dot",
        "map_cal_system_font": "System font",
        "map_cal_system_offset_x": "System text X",
        "map_cal_system_offset_y": "System text Y",
        "map_cal_region_radius": "Region dot",
        "map_cal_region_font": "Region font",
        "map_cal_region_offset_x": "Region text X",
        "map_cal_region_offset_y": "Region text Y",
        "map_cal_gate_width": "Gate width",
        "map_cal_marker_scale": "Marker scale",
        "map_cal_label_min_zoom": "Label min zoom",
        "map_cal_reset": "Reset calibration",
        "map_cal_metrics": "Current zoom: {zoom} · Last render: {render} ms",
        "map_expansion_group": "Connected-region expansion",
        "map_external_depth_prefix": "Extra maps: ",
        "map_auto_expand_danger": "Automatically include systems covered by Danger Zone",
        "map_danger_characters": "Danger characters: {names}",
        "map_danger_no_characters": "No characters selected in Intel & Danger.",
        "map_danger_owners": "Danger Zone: {jumps} jumps · {names}",
        "map_selected_danger": "Danger Zone: {jumps} jumps from {names}",
        "map_region_status_extended": "{region}: {systems} regional systems · {external} connected systems · {characters} characters · {escalations} escalations.",
        "map_render_error": "The regional map could not be rendered: {error}",
    },
    "pt-BR": {
        "tab_market_monitoring": "Monitoramento de Mercado",
        "tab_intel_monitoring": "Intel e Danger",
        "intel_info": "O monitoramento de intel é independente do mercado de 10/10. Ele lê somente os canais de intel selecionados abaixo e alerta quando uma informação entra na Danger Zone de algum personagem marcado, ou quando encontra uma regra de Always Trigger.",
        "intel_channels_group": "Canais de chat de intel",
        "intel_channel_patterns": "Filtros no nome:",
        "intel_danger_group": "Personagens da Danger Zone",
        "intel_danger_jumps": "Alcance em jumps:",
        "intel_characters_hint": "Marque todos os personagens conectados cujos sistemas próximos devem disparar alertas de perigo.",
        "intel_rules_group": "Regras das mensagens de intel",
        "intel_triggers": "Triggers\n(vazio = qualquer reporte com sistema)",
        "intel_clear_markers": "Clear / CLR",
        "intel_ignore_markers": "Ignorar",
        "intel_always_triggers": "Always Trigger\n(mesmo fora da danger)",
        "intel_sound": "Som do alerta de intel:",
        "intel_apply": "Salvar configurações de intel",
        "intel_settings_saved": "Configurações de Intel e Danger salvas.",
        "intel_history": "Histórico de intel",
        "intel_clear_history": "Limpar histórico de intel",
        "intel_history_time": "Hora", "intel_history_channel": "Canal", "intel_history_author": "Autor",
        "intel_history_systems": "Sistemas", "intel_history_state": "Estado", "intel_history_message": "Mensagem",
        "intel_state_intel": "Intel", "intel_state_alert": "PERIGO", "intel_state_clear": "Clear",
        "intel_alert_title": "PEARL, perigo no intel",
        "intel_alert_distance": "{systems}: {jumps} jumps de {characters}",
        "intel_alert_always": "Always Trigger: {systems}",
        "intel_alert_status": "ALERTA DE INTEL: {detail}",
        "intel_unknown_system": "sistema desconhecido",
        "map_calibration_toggle": "Ajustes temporários",
        "map_calibration_title": "Calibração visual temporária",
        "map_cal_system_radius": "Bolinha do sistema",
        "map_cal_system_font": "Fonte do sistema",
        "map_cal_system_offset_x": "Texto sistema X",
        "map_cal_system_offset_y": "Texto sistema Y",
        "map_cal_region_radius": "Bolinha da região",
        "map_cal_region_font": "Fonte da região",
        "map_cal_region_offset_x": "Texto região X",
        "map_cal_region_offset_y": "Texto região Y",
        "map_cal_gate_width": "Espessura das conexões",
        "map_cal_marker_scale": "Escala dos marcadores",
        "map_cal_label_min_zoom": "Zoom mínimo dos nomes",
        "map_cal_reset": "Restaurar ajustes",
        "map_cal_metrics": "Zoom atual: {zoom} · Última renderização: {render} ms",
        "map_expansion_group": "Expansão de regiões conectadas",
        "map_external_depth_prefix": "Mapas extras: ",
        "map_auto_expand_danger": "Incluir automaticamente sistemas cobertos pela Danger Zone",
        "map_danger_characters": "Personagens da Danger: {names}",
        "map_danger_no_characters": "Nenhum personagem marcado em Intel e Danger.",
        "map_danger_owners": "Danger Zone: {jumps} jumps · {names}",
        "map_selected_danger": "Danger Zone: {jumps} jumps de {names}",
        "map_region_status_extended": "{region}: {systems} sistemas da região · {external} sistemas conectados · {characters} personagens · {escalations} escalations.",
        "map_render_error": "O mapa regional não pôde ser renderizado: {error}",
    },
    "es": {
        "tab_market_monitoring": "Monitoreo de mercado", "tab_intel_monitoring": "Intel y peligro",
        "intel_info": "El monitoreo de intel es independiente del mercado 10/10 y alerta dentro de la zona de peligro o por Always Trigger.",
        "intel_channels_group": "Canales de intel", "intel_channel_patterns": "Filtros de nombre:", "intel_danger_group": "Personajes de zona de peligro", "intel_danger_jumps": "Alcance en saltos:", "intel_characters_hint": "Selecciona todos los personajes que deben tener zona de peligro.",
        "intel_rules_group": "Reglas de intel", "intel_triggers": "Triggers\n(vacío = cualquier sistema)", "intel_clear_markers": "Clear / CLR", "intel_ignore_markers": "Ignorar", "intel_always_triggers": "Always Trigger\n(fuera de peligro)", "intel_sound": "Sonido de intel:", "intel_apply": "Guardar intel", "intel_settings_saved": "Configuración de intel guardada.", "intel_history": "Historial de intel", "intel_clear_history": "Borrar historial", "intel_history_time": "Hora", "intel_history_channel": "Canal", "intel_history_author": "Autor", "intel_history_systems": "Sistemas", "intel_history_state": "Estado", "intel_history_message": "Mensaje", "intel_state_intel": "Intel", "intel_state_alert": "PELIGRO", "intel_state_clear": "Clear", "intel_alert_title": "Peligro de intel PEARL", "intel_alert_distance": "{systems}: {jumps} saltos de {characters}", "intel_alert_always": "Always Trigger: {systems}", "intel_alert_status": "ALERTA INTEL: {detail}", "intel_unknown_system": "sistema desconocido",
        "map_calibration_toggle": "Calibración", "map_calibration_title": "Calibración visual temporal", "map_cal_system_radius": "Punto sistema", "map_cal_system_font": "Fuente sistema", "map_cal_system_offset_x": "Texto sistema X", "map_cal_system_offset_y": "Texto sistema Y", "map_cal_region_radius": "Punto región", "map_cal_region_font": "Fuente región", "map_cal_region_offset_x": "Texto región X", "map_cal_region_offset_y": "Texto región Y", "map_cal_gate_width": "Grosor conexiones", "map_cal_marker_scale": "Escala marcadores", "map_cal_label_min_zoom": "Zoom mínimo nombres", "map_cal_reset": "Restablecer", "map_cal_metrics": "Zoom: {zoom} · Render: {render} ms", "map_expansion_group": "Expansión de regiones", "map_external_depth_prefix": "Mapas extra: ", "map_auto_expand_danger": "Incluir automáticamente la zona de peligro", "map_danger_characters": "Personajes de peligro: {names}", "map_danger_no_characters": "Ningún personaje seleccionado.", "map_danger_owners": "Zona de peligro: {jumps} saltos · {names}", "map_selected_danger": "Zona de peligro: {jumps} saltos de {names}", "map_region_status_extended": "{region}: {systems} sistemas · {external} conectados · {characters} personajes · {escalations} escalations.", "map_render_error": "No se pudo renderizar el mapa: {error}"
    },
    "fr": {
        "tab_market_monitoring": "Surveillance du marché", "tab_intel_monitoring": "Intel et danger",
        "intel_info": "La surveillance intel est indépendante du marché 10/10 et alerte dans la zone de danger ou avec Always Trigger.", "intel_channels_group": "Canaux intel", "intel_channel_patterns": "Filtres de nom :", "intel_danger_group": "Personnages de la zone de danger", "intel_danger_jumps": "Portée en sauts :", "intel_characters_hint": "Sélectionnez les personnages concernés.", "intel_rules_group": "Règles intel", "intel_triggers": "Triggers\n(vide = tout rapport système)", "intel_clear_markers": "Clear / CLR", "intel_ignore_markers": "Ignorer", "intel_always_triggers": "Always Trigger\n(hors danger)", "intel_sound": "Son intel :", "intel_apply": "Enregistrer intel", "intel_settings_saved": "Paramètres intel enregistrés.", "intel_history": "Historique intel", "intel_clear_history": "Effacer l’historique", "intel_history_time": "Heure", "intel_history_channel": "Canal", "intel_history_author": "Auteur", "intel_history_systems": "Systèmes", "intel_history_state": "État", "intel_history_message": "Message", "intel_state_intel": "Intel", "intel_state_alert": "DANGER", "intel_state_clear": "Clear", "intel_alert_title": "Danger intel PEARL", "intel_alert_distance": "{systems} : {jumps} sauts de {characters}", "intel_alert_always": "Always Trigger : {systems}", "intel_alert_status": "ALERTE INTEL : {detail}", "intel_unknown_system": "système inconnu",
        "map_calibration_toggle": "Calibration", "map_calibration_title": "Calibration visuelle temporaire", "map_cal_system_radius": "Point système", "map_cal_system_font": "Police système", "map_cal_system_offset_x": "Texte système X", "map_cal_system_offset_y": "Texte système Y", "map_cal_region_radius": "Point région", "map_cal_region_font": "Police région", "map_cal_region_offset_x": "Texte région X", "map_cal_region_offset_y": "Texte région Y", "map_cal_gate_width": "Épaisseur connexions", "map_cal_marker_scale": "Échelle marqueurs", "map_cal_label_min_zoom": "Zoom minimum noms", "map_cal_reset": "Réinitialiser", "map_cal_metrics": "Zoom : {zoom} · Rendu : {render} ms", "map_expansion_group": "Extension des régions", "map_external_depth_prefix": "Cartes extra : ", "map_auto_expand_danger": "Inclure automatiquement la zone de danger", "map_danger_characters": "Personnages danger : {names}", "map_danger_no_characters": "Aucun personnage sélectionné.", "map_danger_owners": "Zone de danger : {jumps} sauts · {names}", "map_selected_danger": "Zone de danger : {jumps} sauts de {names}", "map_region_status_extended": "{region} : {systems} systèmes · {external} connectés · {characters} personnages · {escalations} escalations.", "map_render_error": "La carte n’a pas pu être rendue : {error}"
    },
    "de": {
        "tab_market_monitoring": "Marktüberwachung", "tab_intel_monitoring": "Intel und Gefahr",
        "intel_info": "Intel-Überwachung ist vom 10/10-Markt getrennt und warnt in der Gefahrenzone oder bei Always Trigger.", "intel_channels_group": "Intel-Kanäle", "intel_channel_patterns": "Namensfilter:", "intel_danger_group": "Gefahrenzonen-Charaktere", "intel_danger_jumps": "Reichweite in Sprüngen:", "intel_characters_hint": "Wähle alle Charaktere für Gefahrenzonen.", "intel_rules_group": "Intel-Regeln", "intel_triggers": "Trigger\n(leer = jeder Systembericht)", "intel_clear_markers": "Clear / CLR", "intel_ignore_markers": "Ignorieren", "intel_always_triggers": "Always Trigger\n(außerhalb Gefahr)", "intel_sound": "Intel-Sound:", "intel_apply": "Intel speichern", "intel_settings_saved": "Intel-Einstellungen gespeichert.", "intel_history": "Intel-Verlauf", "intel_clear_history": "Verlauf löschen", "intel_history_time": "Zeit", "intel_history_channel": "Kanal", "intel_history_author": "Autor", "intel_history_systems": "Systeme", "intel_history_state": "Status", "intel_history_message": "Nachricht", "intel_state_intel": "Intel", "intel_state_alert": "GEFAHR", "intel_state_clear": "Clear", "intel_alert_title": "PEARL Intel-Gefahr", "intel_alert_distance": "{systems}: {jumps} Sprünge von {characters}", "intel_alert_always": "Always Trigger: {systems}", "intel_alert_status": "INTEL-ALARM: {detail}", "intel_unknown_system": "unbekanntes System",
        "map_calibration_toggle": "Kalibrierung", "map_calibration_title": "Temporäre Kartenkalibrierung", "map_cal_system_radius": "Systempunkt", "map_cal_system_font": "Systemschrift", "map_cal_system_offset_x": "Systemtext X", "map_cal_system_offset_y": "Systemtext Y", "map_cal_region_radius": "Regionspunkt", "map_cal_region_font": "Regionsschrift", "map_cal_region_offset_x": "Regionstext X", "map_cal_region_offset_y": "Regionstext Y", "map_cal_gate_width": "Linienbreite", "map_cal_marker_scale": "Markierungsskala", "map_cal_label_min_zoom": "Mindestzoom Namen", "map_cal_reset": "Zurücksetzen", "map_cal_metrics": "Zoom: {zoom} · Render: {render} ms", "map_expansion_group": "Regionsausdehnung", "map_external_depth_prefix": "Zusatzkarten: ", "map_auto_expand_danger": "Gefahrenzone automatisch einbeziehen", "map_danger_characters": "Gefahrencharaktere: {names}", "map_danger_no_characters": "Keine Charaktere ausgewählt.", "map_danger_owners": "Gefahrenzone: {jumps} Sprünge · {names}", "map_selected_danger": "Gefahrenzone: {jumps} Sprünge von {names}", "map_region_status_extended": "{region}: {systems} Systeme · {external} verbundene · {characters} Charaktere · {escalations} Escalations.", "map_render_error": "Karte konnte nicht gerendert werden: {error}"
    },
    "it": {
        "tab_market_monitoring": "Monitoraggio mercato", "tab_intel_monitoring": "Intel e pericolo",
        "intel_info": "Il monitoraggio intel è separato dal mercato 10/10 e avvisa nella zona di pericolo o con Always Trigger.", "intel_channels_group": "Canali intel", "intel_channel_patterns": "Filtri nome:", "intel_danger_group": "Personaggi zona pericolo", "intel_danger_jumps": "Raggio in salti:", "intel_characters_hint": "Seleziona i personaggi da proteggere.", "intel_rules_group": "Regole intel", "intel_triggers": "Trigger\n(vuoto = qualsiasi sistema)", "intel_clear_markers": "Clear / CLR", "intel_ignore_markers": "Ignora", "intel_always_triggers": "Always Trigger\n(fuori pericolo)", "intel_sound": "Suono intel:", "intel_apply": "Salva intel", "intel_settings_saved": "Impostazioni intel salvate.", "intel_history": "Cronologia intel", "intel_clear_history": "Cancella cronologia", "intel_history_time": "Ora", "intel_history_channel": "Canale", "intel_history_author": "Autore", "intel_history_systems": "Sistemi", "intel_history_state": "Stato", "intel_history_message": "Messaggio", "intel_state_intel": "Intel", "intel_state_alert": "PERICOLO", "intel_state_clear": "Clear", "intel_alert_title": "Pericolo intel PEARL", "intel_alert_distance": "{systems}: {jumps} salti da {characters}", "intel_alert_always": "Always Trigger: {systems}", "intel_alert_status": "ALLARME INTEL: {detail}", "intel_unknown_system": "sistema sconosciuto",
        "map_calibration_toggle": "Calibrazione", "map_calibration_title": "Calibrazione visiva temporanea", "map_cal_system_radius": "Punto sistema", "map_cal_system_font": "Font sistema", "map_cal_system_offset_x": "Testo sistema X", "map_cal_system_offset_y": "Testo sistema Y", "map_cal_region_radius": "Punto regione", "map_cal_region_font": "Font regione", "map_cal_region_offset_x": "Testo regione X", "map_cal_region_offset_y": "Testo regione Y", "map_cal_gate_width": "Spessore connessioni", "map_cal_marker_scale": "Scala indicatori", "map_cal_label_min_zoom": "Zoom minimo nomi", "map_cal_reset": "Ripristina", "map_cal_metrics": "Zoom: {zoom} · Render: {render} ms", "map_expansion_group": "Espansione regioni", "map_external_depth_prefix": "Mappe extra: ", "map_auto_expand_danger": "Includi automaticamente la zona di pericolo", "map_danger_characters": "Personaggi pericolo: {names}", "map_danger_no_characters": "Nessun personaggio selezionato.", "map_danger_owners": "Zona pericolo: {jumps} salti · {names}", "map_selected_danger": "Zona pericolo: {jumps} salti da {names}", "map_region_status_extended": "{region}: {systems} sistemi · {external} collegati · {characters} personaggi · {escalations} escalation.", "map_render_error": "Impossibile renderizzare la mappa: {error}"
    },
    "ru": {
        "tab_market_monitoring": "Мониторинг рынка", "tab_intel_monitoring": "Разведка и опасность",
        "intel_info": "Мониторинг разведки отделён от рынка 10/10 и предупреждает в опасной зоне или по Always Trigger.", "intel_channels_group": "Каналы разведки", "intel_channel_patterns": "Фильтры имени:", "intel_danger_group": "Персонажи опасной зоны", "intel_danger_jumps": "Радиус в прыжках:", "intel_characters_hint": "Выберите всех защищаемых персонажей.", "intel_rules_group": "Правила разведки", "intel_triggers": "Триггеры\n(пусто = любой системный отчёт)", "intel_clear_markers": "Clear / CLR", "intel_ignore_markers": "Игнорировать", "intel_always_triggers": "Always Trigger\n(вне зоны)", "intel_sound": "Звук разведки:", "intel_apply": "Сохранить", "intel_settings_saved": "Настройки разведки сохранены.", "intel_history": "История разведки", "intel_clear_history": "Очистить историю", "intel_history_time": "Время", "intel_history_channel": "Канал", "intel_history_author": "Автор", "intel_history_systems": "Системы", "intel_history_state": "Состояние", "intel_history_message": "Сообщение", "intel_state_intel": "Разведка", "intel_state_alert": "ОПАСНОСТЬ", "intel_state_clear": "Clear", "intel_alert_title": "Опасность PEARL", "intel_alert_distance": "{systems}: {jumps} прыжков от {characters}", "intel_alert_always": "Always Trigger: {systems}", "intel_alert_status": "ТРЕВОГА: {detail}", "intel_unknown_system": "неизвестная система",
        "map_calibration_toggle": "Калибровка", "map_calibration_title": "Временная калибровка карты", "map_cal_system_radius": "Точка системы", "map_cal_system_font": "Шрифт системы", "map_cal_system_offset_x": "Текст системы X", "map_cal_system_offset_y": "Текст системы Y", "map_cal_region_radius": "Точка региона", "map_cal_region_font": "Шрифт региона", "map_cal_region_offset_x": "Текст региона X", "map_cal_region_offset_y": "Текст региона Y", "map_cal_gate_width": "Толщина линий", "map_cal_marker_scale": "Масштаб маркеров", "map_cal_label_min_zoom": "Мин. масштаб имён", "map_cal_reset": "Сбросить", "map_cal_metrics": "Масштаб: {zoom} · Рендер: {render} мс", "map_expansion_group": "Расширение регионов", "map_external_depth_prefix": "Доп. карты: ", "map_auto_expand_danger": "Автоматически включать опасную зону", "map_danger_characters": "Персонажи опасности: {names}", "map_danger_no_characters": "Персонажи не выбраны.", "map_danger_owners": "Опасная зона: {jumps} прыжков · {names}", "map_selected_danger": "Опасная зона: {jumps} прыжков от {names}", "map_region_status_extended": "{region}: {systems} систем · {external} связанных · {characters} персонажей · {escalations} эскалаций.", "map_render_error": "Не удалось отобразить карту: {error}"
    },
    "zh-CN": {
        "tab_market_monitoring": "市场监控", "tab_intel_monitoring": "情报与危险区",
        "intel_info": "情报监控与 10/10 市场监控相互独立，仅在危险区内或匹配 Always Trigger 时报警。", "intel_channels_group": "情报频道", "intel_channel_patterns": "名称过滤：", "intel_danger_group": "危险区角色", "intel_danger_jumps": "跳数范围：", "intel_characters_hint": "选择需要建立危险区的角色。", "intel_rules_group": "情报规则", "intel_triggers": "触发词\n(留空=任何星系报告)", "intel_clear_markers": "Clear / CLR", "intel_ignore_markers": "忽略", "intel_always_triggers": "Always Trigger\n(危险区外也报警)", "intel_sound": "情报提示音：", "intel_apply": "保存情报设置", "intel_settings_saved": "情报设置已保存。", "intel_history": "情报历史", "intel_clear_history": "清空历史", "intel_history_time": "时间", "intel_history_channel": "频道", "intel_history_author": "作者", "intel_history_systems": "星系", "intel_history_state": "状态", "intel_history_message": "消息", "intel_state_intel": "情报", "intel_state_alert": "危险", "intel_state_clear": "Clear", "intel_alert_title": "PEARL 情报危险", "intel_alert_distance": "{systems}：距离 {characters} {jumps} 跳", "intel_alert_always": "Always Trigger：{systems}", "intel_alert_status": "情报警报：{detail}", "intel_unknown_system": "未知星系",
        "map_calibration_toggle": "校准", "map_calibration_title": "临时视觉校准", "map_cal_system_radius": "星系点", "map_cal_system_font": "星系字体", "map_cal_system_offset_x": "星系文字 X", "map_cal_system_offset_y": "星系文字 Y", "map_cal_region_radius": "区域点", "map_cal_region_font": "区域字体", "map_cal_region_offset_x": "区域文字 X", "map_cal_region_offset_y": "区域文字 Y", "map_cal_gate_width": "连接线宽", "map_cal_marker_scale": "标记缩放", "map_cal_label_min_zoom": "名称最小缩放", "map_cal_reset": "重置", "map_cal_metrics": "当前缩放：{zoom} · 渲染：{render} 毫秒", "map_expansion_group": "相邻区域扩展", "map_external_depth_prefix": "额外地图：", "map_auto_expand_danger": "自动包含危险区覆盖的星系", "map_danger_characters": "危险区角色：{names}", "map_danger_no_characters": "未选择角色。", "map_danger_owners": "危险区：{jumps} 跳 · {names}", "map_selected_danger": "危险区：距 {names} {jumps} 跳", "map_region_status_extended": "{region}：{systems} 个区域星系 · {external} 个相邻星系 · {characters} 个角色 · {escalations} 个远征。", "map_render_error": "地图渲染失败：{error}"
    },
}

for _language, _values in _PEARL_011_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_011_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_011_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_020_TRANSLATIONS = {
    "en": {
        "tab_escalation_planner": "Escalation Planner",
        "tab_map_routes": "Map and Routes",
        "planner_market_monitor": "Market Monitoring",
        "planner_detected_offers": "Detected Offers",
        "planner_active_escalations": "Active Escalations",
        "planner_rules": "Rules and Regions",
        "navigation_group": "Quick routes and automatic planner",
        "navigation_advanced_fuel": "Black Ops and fuel settings",
        "navigation_saved_locations": "Favorites and saved locations",
        "market_volume": "Market pings:",
        "intel_volume": "Danger pings:",
        "performance_ok": "Performance: OK",
        "performance_stall": "UI stall: {ms} ms",
        "performance_log_hint": "Slow operations are recorded in the PEARL log for diagnosis.",
        "map_route_context": "Active: {character} · Location: {system} · Danger: {danger} jumps · Route systems: {route}",
    },
    "pt-BR": {
        "tab_escalation_planner": "Planejador de escalations",
        "tab_map_routes": "Mapa e rotas",
        "planner_market_monitor": "Monitoramento de mercado",
        "planner_detected_offers": "Ofertas detectadas",
        "planner_active_escalations": "Escalations ativas",
        "planner_rules": "Regras e regiões",
        "navigation_group": "Rotas rápidas e planejador automático",
        "navigation_advanced_fuel": "Black Ops e configurações de combustível",
        "navigation_saved_locations": "Favoritos e locais salvos",
        "market_volume": "Pings do mercado:",
        "intel_volume": "Pings da Danger Zone:",
        "performance_ok": "Desempenho: OK",
        "performance_stall": "Travada da interface: {ms} ms",
        "performance_log_hint": "Operações lentas são registradas no log do PEARL para diagnóstico.",
        "map_route_context": "Ativo: {character} · Local: {system} · Danger: {danger} jumps · Sistemas na rota: {route}",
    },
}

for _language, _values in _PEARL_020_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_020_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_020_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_PEARL_030_TRANSLATIONS = {
    "en": {
        "app_subtitle": "EVE Online escalation planner, intel, routes and multibox previews",
        "jump_profile": "Jump ship class:",
        "intel_jump_range_character": "Range origin:",
        "intel_jump_range_value": "Maximum jump range: {range} LY",
        "map_no_character": "No character selected",
        "map_route_legend": "Route layers",
        "map_route_legend_text": "Use the checks below to keep route layers independent.",
        "map_route_plan_layer": "Escalation plan, gold dashed",
        "map_route_current_layer": "Current jump route, cyan",
        "map_route_ansiblex_layer": "Saved Ansiblex network",
        "map_route_gate_layers": "Gate routes by character:",
        "map_route_gate_character": "{name}",
        "map_clear_routes": "Clear routes",
        "map_routes_cleared": "All temporary routes and displayed destinations were cleared.",
        "map_destination_all": "All characters",
        "map_ansiblex_menu": "Ansiblex",
        "map_ansiblex_first": "Select first Ansiblex endpoint",
        "map_ansiblex_second": "Select second Ansiblex endpoint",
        "map_destination_result": "Destination sent: {successes}. Failed: {failures}.",
        "map_calibration_toggle": "Adjustments",
        "map_calibration_title": "Visual Calibration",
        "ansiblex_group": "Ansiblex network and hybrid routes",
        "ansiblex_use_suggestions": "Use active Ansiblex in suggested jump routes",
        "ansiblex_max_normal_gates": "Maximum normal gates:",
        "ansiblex_import": "Import / paste",
        "ansiblex_discover": "Discover with ESI",
        "ansiblex_toggle_state": "Enable / disable",
        "ansiblex_remove": "Remove",
        "ansiblex_first_selected": "First Ansiblex endpoint: {system}. Select the second endpoint.",
        "ansiblex_select_first": "Select the first Ansiblex endpoint before the second.",
        "ansiblex_same_system": "The two Ansiblex endpoints must be different systems.",
        "ansiblex_created": "Ansiblex created: {start} ↔ {end}.",
        "ansiblex_import_title": "Import Ansiblex network",
        "ansiblex_import_prompt": "Paste SMT links, alliance exports, or one SYSTEM -> SYSTEM pair per line:",
        "ansiblex_import_none": "No valid Ansiblex pair was found.",
        "ansiblex_imported": "Imported {count} Ansiblex connection(s).",
        "ansiblex_disabled_reason": "Disabled manually / under attack",
        "ansiblex_authorize_structure_search": "Authorize structure search in EVE SSO, then return to PEARL.",
        "ansiblex_discovering": "Searching accessible Ansiblex structures through ESI...",
        "ansiblex_discovered": "ESI discovery added or updated {count} Ansiblex connection(s). Unknown pairs can still be added manually.",
        "route_step_jump": "JUMP",
        "route_step_bridge": "CYNO BRIDGE",
        "route_step_gate": "GATE",
        "route_step_ansiblex": "ANSIBLEX",
        "navigation_result_hybrid": "Cyno support from {cyno_origin}: {cyno_bridges} bridge(s) + {cyno_gates} gates + {cyno_ansiblex} Ansiblex ({cyno_steps} steps) · Jump origin {jump_origin}: {light_years} LY direct · JDC {jdc}, max {maximum} LY · Suggested: {jumps} jumps, {ansiblex} Ansiblex, {normal_gates} normal gates.",
        "navigation_recommended_summary_hybrid": "{stops} escalation stops · {jumps} jump-drive jumps · {ansiblex} Ansiblex · {gates} normal gates · {light_years} LY · Fuel {fuel} {isotope} · {cost}",
    },
    "pt-BR": {
        "app_subtitle": "Planejador de escalations, intel, rotas e previews multibox do EVE Online",
        "jump_profile": "Classe da nave de jump:",
        "intel_jump_range_character": "Origem do alcance:",
        "intel_jump_range_value": "Alcance máximo de jump: {range} LY",
        "map_no_character": "Nenhum personagem selecionado",
        "map_route_legend": "Camadas de rotas",
        "map_route_legend_text": "Use as caixas abaixo para manter cada rota independente.",
        "map_route_plan_layer": "Plano de escalations, dourado tracejado",
        "map_route_current_layer": "Rota de jump atual, ciano",
        "map_route_ansiblex_layer": "Rede de Ansiblex salva",
        "map_route_gate_layers": "Rotas de gates por personagem:",
        "map_route_gate_character": "{name}",
        "map_clear_routes": "Limpar rotas",
        "map_routes_cleared": "Todas as rotas temporárias e destinos exibidos foram limpos.",
        "map_destination_all": "Todos os personagens",
        "map_ansiblex_menu": "Ansiblex",
        "map_ansiblex_first": "Selecionar primeiro Ansiblex",
        "map_ansiblex_second": "Selecionar segundo Ansiblex",
        "map_destination_result": "Destino enviado: {successes}. Falhou: {failures}.",
        "map_calibration_toggle": "Ajustes",
        "map_calibration_title": "Calibração Visual",
        "ansiblex_group": "Rede de Ansiblex e rotas híbridas",
        "ansiblex_use_suggestions": "Usar Ansiblex ativos nas rotas de jump sugeridas",
        "ansiblex_max_normal_gates": "Máximo de gates normais:",
        "ansiblex_import": "Importar / colar",
        "ansiblex_discover": "Descobrir por ESI",
        "ansiblex_toggle_state": "Ativar / desativar",
        "ansiblex_remove": "Remover",
        "ansiblex_first_selected": "Primeiro Ansiblex: {system}. Selecione o segundo sistema.",
        "ansiblex_select_first": "Selecione o primeiro Ansiblex antes do segundo.",
        "ansiblex_same_system": "As duas pontas do Ansiblex precisam ser sistemas diferentes.",
        "ansiblex_created": "Ansiblex criado: {start} ↔ {end}.",
        "ansiblex_import_title": "Importar rede de Ansiblex",
        "ansiblex_import_prompt": "Cole links do SMT, exportações da aliança ou um par SISTEMA -> SISTEMA por linha:",
        "ansiblex_import_none": "Nenhum par válido de Ansiblex foi encontrado.",
        "ansiblex_imported": "Foram importadas {count} conexão(ões) de Ansiblex.",
        "ansiblex_disabled_reason": "Desabilitado manualmente / sob ataque",
        "ansiblex_authorize_structure_search": "Autorize a busca de estruturas no EVE SSO e volte ao PEARL.",
        "ansiblex_discovering": "Procurando estruturas Ansiblex acessíveis pelo ESI...",
        "ansiblex_discovered": "A descoberta ESI adicionou ou atualizou {count} conexão(ões). Pares desconhecidos ainda podem ser adicionados manualmente.",
        "route_step_jump": "JUMP",
        "route_step_bridge": "BRIDGE DO CYNO",
        "route_step_gate": "GATE",
        "route_step_ansiblex": "ANSIBLEX",
        "navigation_result_hybrid": "Suporte do cyno desde {cyno_origin}: {cyno_bridges} bridge(s) + {cyno_gates} gates + {cyno_ansiblex} Ansiblex ({cyno_steps} etapas) · Origem do jump {jump_origin}: {light_years} LY direto · JDC {jdc}, máximo {maximum} LY · Sugestão: {jumps} jumps, {ansiblex} Ansiblex e {normal_gates} gates normais.",
        "navigation_recommended_summary_hybrid": "{stops} escalations · {jumps} jumps de jump drive · {ansiblex} Ansiblex · {gates} gates normais · {light_years} LY · Combustível {fuel} {isotope} · {cost}",
    },
}

for _language, _values in _PEARL_030_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_030_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_030_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_031_TRANSLATIONS = {
    "en": {
        "map_market_offers_here": "Available market escalations here: {count}",
        "navigation_clear_temporary": "Clear quick route",
        "navigation_clear_current": "Clear current route",
        "navigation_clear_recommended": "Clear escalation plan",
        "navigation_temporary_cleared": "The quick route was cleared. Fuel expenses were not changed.",
        "navigation_current_cleared": "The current jump and selected character gate route were cleared. Fuel expenses were not changed.",
        "navigation_recommended_cleared": "The suggested escalation route was cleared. Fuel expenses were not changed.",
    },
    "pt-BR": {
        "map_market_offers_here": "Escalations disponíveis no mercado neste sistema: {count}",
        "navigation_clear_temporary": "Limpar rota rápida",
        "navigation_clear_current": "Limpar rota atual",
        "navigation_clear_recommended": "Limpar plano de escalations",
        "navigation_temporary_cleared": "A rota rápida foi limpa. Os gastos de combustível não foram alterados.",
        "navigation_current_cleared": "A rota de jump atual e a rota de gates do personagem selecionado foram limpas. Os gastos de combustível não foram alterados.",
        "navigation_recommended_cleared": "A rota sugerida entre escalations foi limpa. Os gastos de combustível não foram alterados.",
    },
}

for _language, _values in _PEARL_031_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_031_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_031_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V040_TRANSLATIONS = {
    "en": {
        "tab_timers": "Timers", "timers_current_group": "Current activity", "timers_summary_group": "Statistics",
        "timers_history_group": "Activity history", "timers_activity": "Activity:", "timers_escalation": "Escalation:",
        "timers_system": "System:", "timers_notes": "Notes:", "timers_start": "Start", "timers_resume": "Resume",
        "timers_pause": "Pause", "timers_finish": "Finish", "timers_cancel": "Cancel", "timers_duplicate": "Use again",
        "timers_delete": "Delete", "timers_clear": "Clear history", "timers_date": "Date", "timers_duration": "Duration",
        "timers_no_escalation": "No linked escalation", "timers_default_activity": "Activity", "timers_last": "Last: {value}",
        "timers_best": "Best: {value}", "timers_average": "Average: {value}", "timers_count": "Completed: {value}",
        "timers_clear_title": "Clear timer history?", "timers_clear_confirm": "Remove all recorded activity times?",
        "map_detach": "Detach map", "map_attach": "Return map", "map_opacity": "Map opacity", "map_window_top": "Detached map always on top",
        "map_intel_log": "Intel log", "map_kill_log": "Regional losses", "map_kill_current_region": "Current region",
        "map_kill_refresh": "Refresh losses", "map_kill_region": "Region:", "map_kill_time": "Time", "map_kill_system": "System",
        "map_kill_ship": "Ship", "map_kill_pilot": "Pilot", "map_kill_affiliation": "Corporation / alliance", "map_kill_value": "Value",
        "navigation_point_a": "Origin (Point A)", "navigation_point_b": "Destination (Point B)",
        "navigation_final_escalation": "Desired final escalation (optional)", "navigation_hybrid_hint": "Use active Ansiblex and optionally a limited number of normal gates when suggesting the escalation plan.",
        "settings_group": "Settings", "esi_group": "ESI characters",
    },
    "pt-BR": {
        "tab_timers": "Timers", "timers_current_group": "Atividade atual", "timers_summary_group": "Estatísticas",
        "timers_history_group": "Histórico de tempos", "timers_activity": "Atividade:", "timers_escalation": "Escalation:",
        "timers_system": "Sistema:", "timers_notes": "Observações:", "timers_start": "Iniciar", "timers_resume": "Continuar",
        "timers_pause": "Pausar", "timers_finish": "Concluir", "timers_cancel": "Cancelar", "timers_duplicate": "Usar novamente",
        "timers_delete": "Excluir", "timers_clear": "Limpar histórico", "timers_date": "Data", "timers_duration": "Duração",
        "timers_no_escalation": "Sem escalation vinculada", "timers_default_activity": "Atividade", "timers_last": "Último: {value}",
        "timers_best": "Melhor: {value}", "timers_average": "Média: {value}", "timers_count": "Concluídas: {value}",
        "timers_clear_title": "Limpar histórico dos timers?", "timers_clear_confirm": "Remover todos os tempos registrados?",
        "map_detach": "Destacar mapa", "map_attach": "Devolver mapa", "map_opacity": "Opacidade do mapa", "map_window_top": "Mapa destacado sempre acima",
        "map_intel_log": "Log de intel", "map_kill_log": "Naves destruídas na região", "map_kill_current_region": "Região atual",
        "map_kill_refresh": "Atualizar perdas", "map_kill_region": "Região:", "map_kill_time": "Hora", "map_kill_system": "Sistema",
        "map_kill_ship": "Nave", "map_kill_pilot": "Piloto", "map_kill_affiliation": "Corporação / aliança", "map_kill_value": "Valor",
        "navigation_point_a": "Origem (Ponto A)", "navigation_point_b": "Destino (Ponto B)",
        "navigation_final_escalation": "Última escalation desejada (opcional)", "navigation_hybrid_hint": "Permite usar Ansiblex ativos e, opcionalmente, uma quantidade limitada de gates normais na sugestão do plano de escalations.",
        "settings_group": "Configurações", "esi_group": "Personagens ESI",
    },
}
for _lang, _values in _PEARL_V040_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V040_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V040_FINAL_TRANSLATIONS = {
    "en": {
        "fuel_group": "Jump Planner",
        "fuel_ship": "Ship:",
        "navigation_advanced_fuel": "Jump Planner",
        "navigation_group": "Point A → Point B and escalation planner",
        "map_layer_jump_range": "Jump Planner range",
        "intel_filter_channel": "Channel:",
        "intel_filter_type": "Type:",
        "intel_filter_all_channels": "All channels",
        "intel_filter_all": "All",
        "intel_filter_trigger": "Trigger",
        "intel_filter_clear": "Clear",
        "intel_filter_ignore": "Ignore",
        "intel_filter_always": "Always Trigger",
        "intel_clear_display": "Clear display",
        "intel_state_trigger": "Trigger",
        "intel_state_ignore": "Ignore",
        "intel_state_always": "Always Trigger",
        "map_kill_reference": "Standings reference:",
        "map_kill_sync_blues": "Authorize / sync blues",
        "map_kill_manual_corporations": "Manual blue corporation IDs:",
        "map_kill_manual_alliances": "Manual blue alliance IDs:",
        "map_kill_classification": "Classification",
        "map_kill_blue": "Blue",
        "map_kill_neutral": "Neutral",
        "map_kill_updating": "Updating regional losses...",
        "map_kill_count_status": "{count} recent player losses · updates every 10 minutes",
        "map_kill_failed": "Update failed; cached entries kept: {error}",
        "map_kill_contacts_authorizing": "Waiting for EVE SSO contact authorization...",
        "map_kill_contacts_loading": "Loading positive personal, corporation and alliance contacts...",
        "map_kill_contacts_loaded": "Blues loaded: {characters} characters, {corporations} corporations and {alliances} alliances.",
        "map_kill_contacts_partial": " Some organization contacts were unavailable; manual lists remain active.",
        "map_kill_contacts_failed": "Could not load contacts. Manual blue lists remain active: {error}",
        "timers_filter": "Escalation filter:",
        "timers_filter_all": "All escalation types",
    },
    "pt-BR": {
        "fuel_group": "Jump Planner",
        "fuel_ship": "Nave:",
        "navigation_advanced_fuel": "Jump Planner",
        "navigation_group": "Rota A → B e planejador de escalations",
        "map_layer_jump_range": "Alcance do Jump Planner",
        "intel_filter_channel": "Canal:",
        "intel_filter_type": "Tipo:",
        "intel_filter_all_channels": "Todos os canais",
        "intel_filter_all": "Todos",
        "intel_filter_trigger": "Trigger",
        "intel_filter_clear": "Clear",
        "intel_filter_ignore": "Ignore",
        "intel_filter_always": "Always Trigger",
        "intel_clear_display": "Limpar somente a exibição",
        "intel_state_trigger": "Trigger",
        "intel_state_ignore": "Ignore",
        "intel_state_always": "Always Trigger",
        "map_kill_reference": "Referência de standings:",
        "map_kill_sync_blues": "Autorizar / sincronizar blues",
        "map_kill_manual_corporations": "IDs manuais de corporações blue:",
        "map_kill_manual_alliances": "IDs manuais de alianças blue:",
        "map_kill_classification": "Classificação",
        "map_kill_blue": "Blue",
        "map_kill_neutral": "Neutro",
        "map_kill_updating": "Atualizando perdas da região...",
        "map_kill_count_status": "{count} perdas recentes de jogadores · atualização a cada 10 minutos",
        "map_kill_failed": "Falha na atualização; entradas em cache mantidas: {error}",
        "map_kill_contacts_authorizing": "Aguardando autorização de contatos pelo EVE SSO...",
        "map_kill_contacts_loading": "Carregando contatos positivos pessoais, da corporação e da aliança...",
        "map_kill_contacts_loaded": "Blues carregados: {characters} personagens, {corporations} corporações e {alliances} alianças.",
        "map_kill_contacts_partial": " Alguns contatos de organização não estavam disponíveis; as listas manuais continuam ativas.",
        "map_kill_contacts_failed": "Não foi possível carregar contatos. As listas manuais continuam ativas: {error}",
        "timers_filter": "Filtro de escalation:",
        "timers_filter_all": "Todos os tipos de escalation",
    },
}
for _lang, _values in _PEARL_V040_FINAL_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V040_FINAL_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V040_FINAL_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_PEARL_V040_LAYOUT_FIX_TRANSLATIONS = {
    "en": {
        "esi_top_button": "ESI",
        "ui_export_measurements": "Export measurements",
        "ui_export_measurements_tooltip": "Export window, tab, splitter, font and visual metrics for future PEARL versions.",
        "ui_export_measurements_title": "Export PEARL UI measurements",
        "ui_export_measurements_done": "UI measurements exported to {path}",
        "ui_export_measurements_failed": "Could not export UI measurements: {error}",
        "map_show_handles": "Show move / resize handles",
        "navigation_ab_group": "Route from Point A to Point B",
        "navigation_escalation_group": "Route between active escalations",
        "navigation_quick_escalation": "Escalations ▾",
        "navigation_route_mode": "Route mode / ship:",
        "navigation_route_mode_choose": "Select how the route will be calculated",
        "navigation_route_mode_gates": "Gates only / common ship",
        "navigation_route_mode_required": "Choose a route mode or jump-capable ship before calculating. The route-mode group was opened below.",
        "navigation_need_two_escalations": "Add at least 2 escalations to calculate the route.",
        "navigation_use_ansiblex_gates": "Use Ansiblex in gate routes",
        "navigation_gate_ansiblex_hint": "When enabled, active Ansiblex links may replace ordinary stargates while keeping the route entirely gate-based.",
        "navigation_result_gates": "Gate route from {origin} to {destination}: {gates} normal gates, {ansiblex} Ansiblex, {steps} total steps.",
        "navigation_recommended_summary_gates": "{stops} escalation stops · {gates} normal gates · {ansiblex} Ansiblex · {steps} total steps",
        "fuel_group": "Route mode and Jump Planner",
        "navigation_advanced_fuel": "Route mode and ship",
    },
    "pt-BR": {
        "esi_top_button": "ESI",
        "ui_export_measurements": "Exportar medidas",
        "ui_export_measurements_tooltip": "Exporta medidas de janelas, abas, divisores, fontes e padrões visuais para servir de referência nas próximas versões.",
        "ui_export_measurements_title": "Exportar medidas da interface do PEARL",
        "ui_export_measurements_done": "Medidas da interface exportadas para {path}",
        "ui_export_measurements_failed": "Não foi possível exportar as medidas da interface: {error}",
        "map_show_handles": "Mostrar alças para mover / redimensionar",
        "navigation_ab_group": "Rota do Ponto A ao Ponto B",
        "navigation_escalation_group": "Rota entre as escalations ativas",
        "navigation_quick_escalation": "Escalations ▾",
        "navigation_route_mode": "Modo da rota / nave:",
        "navigation_route_mode_choose": "Selecione como a rota será calculada",
        "navigation_route_mode_gates": "Somente gates / nave comum",
        "navigation_route_mode_required": "Escolha o modo da rota ou uma nave com jump antes de calcular. O grupo de seleção foi aberto abaixo.",
        "navigation_need_two_escalations": "Adicione pelo menos 2 escalations para calcular a rota.",
        "navigation_use_ansiblex_gates": "Usar Ansiblex nas rotas por gates",
        "navigation_gate_ansiblex_hint": "Quando habilitado, conexões Ansiblex ativas podem substituir gates normais, mantendo a rota inteiramente baseada em gates.",
        "navigation_result_gates": "Rota por gates de {origin} até {destination}: {gates} gates normais, {ansiblex} Ansiblex e {steps} etapas no total.",
        "navigation_recommended_summary_gates": "{stops} escalations · {gates} gates normais · {ansiblex} Ansiblex · {steps} etapas no total",
        "fuel_group": "Modo da rota e Jump Planner",
        "navigation_advanced_fuel": "Modo da rota e nave",
    },
}
for _lang, _values in _PEARL_V040_LAYOUT_FIX_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V040_LAYOUT_FIX_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V040_LAYOUT_FIX_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_PEARL_V042_TRANSLATIONS = {
    "en": {
        "map_compact_feeds": "Feeds",
        "map_compact_panels": "Panels",
        "map_kill_options": "Blue / standings options",
    },
    "pt-BR": {
        "map_compact_feeds": "Intel / zKill",
        "map_compact_panels": "Painéis",
        "map_kill_options": "Opções de blues / standings",
    },
}
for _lang, _values in _PEARL_V042_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V042_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V042_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_PEARL_V043_TRANSLATIONS = {
    "en": {
        "map_kill_settings_tooltip": "Configure region, standings reference and manual blue lists.",
        "map_kill_settings_title": "Regional losses settings",
        "map_kill_mixed": "Mixed",
        "map_kill_battle_tooltip": "{count} grouped losses · {summary}. Double-click to open the compact battle report.",
        "map_kill_demo_status": "Screen test · recent losses and compact battle report simulation",
        "map_kill_open_individual": "Open selected killmail",
        "map_kill_open_battle": "Open related battle on zKillboard",
        "intel_feed_settings_tooltip": "Configure monitored channels, filters and feed options.",
        "intel_feed_settings_title": "Intel feed settings",
        "intel_open_monitor_settings": "Open Intel monitoring settings",
        "navigation_route_use_hybrid": "Use Ansiblex and hybrid routes",
        "close": "Close",
    },
    "pt-BR": {
        "map_kill_settings_tooltip": "Configura região, personagem de referência de standings e listas manuais de blues.",
        "map_kill_settings_title": "Configurações das perdas regionais",
        "map_kill_mixed": "Misto",
        "map_kill_battle_tooltip": "{count} perdas agrupadas · {summary}. Clique duas vezes para abrir o battlereport compacto.",
        "map_kill_demo_status": "Teste de tela · perdas recentes e simulação de battlereport compacto",
        "map_kill_open_individual": "Abrir killmail selecionado",
        "map_kill_open_battle": "Abrir batalha relacionada no zKillboard",
        "intel_feed_settings_tooltip": "Configura os canais monitorados, filtros e opções do feed.",
        "intel_feed_settings_title": "Configurações do feed de Intel",
        "intel_open_monitor_settings": "Abrir configurações do monitor de Intel",
        "navigation_route_use_hybrid": "Usar Ansiblex e rotas híbridas",
        "close": "Fechar",
    },
}
for _lang, _values in _PEARL_V043_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V043_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V043_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V044_TRANSLATIONS = {
    "en": {
        "navigation_ab_group": "Route / Jump Planner",
        "navigation_escalation_group": "Escalation Route / Jump Planner",
        "navigation_point_a": "Origin",
        "navigation_point_b": "Destination",
        "navigation_route_mode": "Travel mode:",
        "navigation_route_mode_choose": "Stargates",
        "navigation_route_mode_gates": "Stargates",
        "navigation_route_settings_title": "Route / jump settings",
        "navigation_escalation_settings_title": "Escalation route / jump settings",
        "navigation_jump_settings_tooltip": "Configure ship, cyno character, skills, hybrid routing and fuel.",
        "navigation_no_character": "No ESI character selected",
        "jump_fuel_group": "Ship and fuel calculation",
        "jump_ship_label": "Ship:",
        "jump_fuel_note": "Fuel consumption and isotope are loaded from the current EVE SDE when available. Configure the per-LY value only when needed.",
        "fuel_consumption": "Fuel units per LY:",
        "fuel_consumption_hint": "Loaded from the current EVE SDE when available. Enter a manual value only when the hull data is unavailable.",
        "navigation_escalation_mode": "Escalation travel mode:",
        "ansiblex_disable_24h_done": "Ansiblex links at {system} disabled for 24 hours.",
        "ansiblex_removed_here": "Ansiblex links connected to {system} removed.",
        "map_ansiblex_disable_24h": "Disable Ansiblex for 24 hours",
        "map_ansiblex_remove_here": "Remove Ansiblex connection",
        "ui_export_performance": "Includes application log tail, active timers and UI stall samples.",
    },
    "pt-BR": {
        "navigation_ab_group": "Planejador de Rotas/Jumps",
        "navigation_escalation_group": "Planejador de Rotas/Jumps entre Escalations",
        "navigation_point_a": "Origem",
        "navigation_point_b": "Destino",
        "navigation_route_mode": "Modo de viagem:",
        "navigation_route_mode_choose": "Stargates",
        "navigation_route_mode_gates": "Stargates",
        "navigation_route_settings_title": "Configurações da rota/jump",
        "navigation_escalation_settings_title": "Configurações da rota/jump entre escalations",
        "navigation_jump_settings_tooltip": "Configura nave, personagem de cyno, skills, rota híbrida e combustível.",
        "navigation_no_character": "Nenhum personagem ESI selecionado",
        "jump_fuel_group": "Nave e cálculo de combustível",
        "jump_ship_label": "Nave:",
        "jump_fuel_note": "O consumo e o isótopo são carregados do SDE atual do EVE quando disponíveis. Configure o valor por LY somente quando necessário.",
        "fuel_consumption": "Unidades de combustível por LY:",
        "fuel_consumption_hint": "Carregado do SDE atual do EVE quando disponível. Informe um valor manual somente quando os dados da nave não estiverem disponíveis.",
        "navigation_escalation_mode": "Modo de viagem das escalations:",
        "ansiblex_disable_24h_done": "Ansiblex ligados a {system} desativados por 24 horas.",
        "ansiblex_removed_here": "Ansiblex ligados a {system} removidos.",
        "map_ansiblex_disable_24h": "Desativar Ansiblex por 24 horas",
        "map_ansiblex_remove_here": "Remover conexão Ansiblex",
        "ui_export_performance": "Inclui o final do log, timers ativos e amostras de travamento da interface.",
    },
}
for _lang, _values in _PEARL_V044_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V044_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V044_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V045_TRANSLATIONS = {
    "en": {
        "map_detach_relocate": "Detach / relocate map",
        "map_display_settings_title": "Detached map settings",
        "map_display_settings_tooltip": "Configure detached map opacity, topmost state, handles and saved position.",
        "map_detached_reset": "Reset position and size",
        "map_market_offers_menu": "10/10 offers",
        "map_market_acquire": "Acquire",
        "map_market_unavailable": "Unavailable",
        "map_market_offer_missing": "This 10/10 offer is no longer available in the recent feed.",
        "map_market_marked_unavailable": "The 10/10 offer in {system} was marked unavailable.",
        "map_set_esi_destination": "Set route",
        "navigation_hybrid_enabled_warning": "Hybrid routes enabled",
        "navigation_hybrid_warning_option": "Show a silent warning when hybrid jump routes are enabled",
        "navigation_jump_hybrid_option": "Use Ansiblex and optional stargates in jump routes",
        "navigation_jump_hybrid_hint": "Disabled by default. When enabled, the jump planner may use active Ansiblex and the configured normal-gate limit between jump legs.",
        "navigation_gate_ansiblex_hint": "Stargate routes use active Ansiblex by default and remain entirely gate-based.",
        "intel_channel_patterns_placeholder": "int\nintel",
        "temporary_fuel_add_expenses": "Add temporary fuel\nto expenses",
    },
    "pt-BR": {
        "map_detach_relocate": "Destacar / realocar mapa",
        "map_display_settings_title": "Configurações do mapa destacado",
        "map_display_settings_tooltip": "Configura opacidade, sempre acima, alças e posição salva do mapa destacado.",
        "map_detached_reset": "Restaurar posição e tamanho",
        "map_market_offers_menu": "Ofertas 10/10",
        "map_market_acquire": "Adquirir",
        "map_market_unavailable": "Indisponível",
        "map_market_offer_missing": "Esta oferta 10/10 não está mais disponível no histórico recente.",
        "map_market_marked_unavailable": "A oferta 10/10 em {system} foi marcada como indisponível.",
        "map_set_esi_destination": "Definir rota",
        "navigation_hybrid_enabled_warning": "Rotas híbridas habilitadas",
        "navigation_hybrid_warning_option": "Mostrar aviso silencioso ao habilitar rotas híbridas de jump",
        "navigation_jump_hybrid_option": "Usar Ansiblex e stargates opcionais nas rotas de jump",
        "navigation_jump_hybrid_hint": "Desativado por padrão. Quando habilitado, o planejador pode usar Ansiblex ativos e o limite configurado de gates normais entre os trechos de jump.",
        "navigation_gate_ansiblex_hint": "Rotas por Stargates usam Ansiblex ativos por padrão e continuam totalmente baseadas em gates.",
        "intel_channel_patterns_placeholder": "int\nintel",
        "temporary_fuel_add_expenses": "Adicionar combustível temporário\naos gastos",
    },
}
for _lang, _values in _PEARL_V045_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V045_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V045_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V045_ANSIBLEX_TRANSLATIONS = {
    "en": {
        "ansiblex_none_here": "No Ansiblex connection is linked to {system}.",
        "ansiblex_disabled_24h": "Ansiblex connections at {system} were disabled for 24 hours.",
    },
    "pt-BR": {
        "ansiblex_none_here": "Nenhuma conexão Ansiblex está ligada a {system}.",
        "ansiblex_disabled_24h": "As conexões Ansiblex em {system} foram desativadas por 24 horas.",
    },
}
for _lang, _values in _PEARL_V045_ANSIBLEX_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V045_ANSIBLEX_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V045_ANSIBLEX_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V046_TRANSLATIONS = {
    "en": {
        "planner_monitored_chats": "Monitored Chats",
        "planner_regions_filters": "Regions and Filters",
        "monitor_settings_tooltip": "Configure chatlog source, monitored chats, sounds and help.",
        "monitor_compact_hint": "Use the gear beside the monitoring button to choose the chatlog folder and monitored channels.",
        "manual_settings_title": "Manual escalation defaults",
        "manual_settings_tooltip": "Configure escalation type, value, duration and default purchase price.",
        "mail_sync_target": "Send to another player (optional):",
        "mail_sync_target_placeholder": "Blank sends the package to the selected character",
        "mail_sync_self_explanation": "The selected character normally sends an EVE Mail to itself containing the compressed JSON package. The package can be exported to another player using the same or a compatible PEARL version. Entering another character name sends the package directly to that player instead.",
        "preview_clients_tab": "Clients",
        "preview_hotswap_tab": "Hotswap order",
        "preview_hotswap_order": "Order",
        "preview_add_selected_window": "➕ Add external window",
    },
    "pt-BR": {
        "planner_monitored_chats": "Chats monitorados",
        "planner_regions_filters": "Regiões e filtros",
        "monitor_settings_tooltip": "Configura a fonte dos chatlogs, chats monitorados, sons e ajuda.",
        "monitor_compact_hint": "Use a engrenagem ao lado do botão de monitoramento para escolher a pasta dos chatlogs e os canais monitorados.",
        "manual_settings_title": "Padrões da escalation manual",
        "manual_settings_tooltip": "Configura tipo de escalation, valor, duração e preço padrão de compra.",
        "mail_sync_target": "Enviar para outro jogador (opcional):",
        "mail_sync_target_placeholder": "Vazio envia o pacote para o próprio personagem selecionado",
        "mail_sync_self_explanation": "Por padrão, o personagem selecionado envia para si mesmo um EVE Mail contendo o pacote JSON compactado. Esse pacote pode ser exportado para outro jogador usando a mesma versão do PEARL ou uma versão compatível. Ao informar outro personagem, o pacote será enviado diretamente para ele.",
        "preview_clients_tab": "Clientes",
        "preview_hotswap_tab": "Ordem de hotswap",
        "preview_hotswap_order": "Ordem",
        "preview_add_selected_window": "➕ Adicionar janela externa",
    },
}
for _lang, _values in _PEARL_V046_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V046_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V046_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V047_TRANSLATIONS = {
    "en": {
        "map_follow_active_client": "Follow active client",
        "map_follow_active_client_tip": "Automatically change the map region when the foreground EVE client changes.",
        "map_kill_alliance": "Alliance",
    },
    "pt-BR": {
        "map_follow_active_client": "Focar no cliente ativo",
        "map_follow_active_client_tip": "Muda automaticamente a região do mapa quando o cliente EVE em primeiro plano mudar.",
        "map_kill_alliance": "Aliança",
    },
}
for _lang, _values in _PEARL_V047_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V047_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V047_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V049_TRANSLATIONS = {
    "en": {
        "preview_hotkey_capture_prompt": "Press the desired hotkey",
        "preview_hotkey_dialog_title": "Set direct hotkey",
        "preview_hotkey_dialog_message": "Press the direct hotkey for {character}. Delete or Backspace clears it.",
        "preview_visibility_group": "Visibility",
        "preview_geometry_group": "Position, size and zoom",
        "preview_direct_hotkey_group": "Direct hotkey",
        "preview_appearance_group": "Opacity and border",
        "preview_watchdog_detail": "Disabled by default. Enable only if DWM thumbnails occasionally disappear. It periodically recreates a missing preview and may cause a brief visual refresh.",
        "esi_reconnect_character": "Reconnect ESI",
        "esi_status_none": "No ESI character selected.",
        "esi_status_complete": "ESI connected with every PEARL permission.",
        "esi_status_reauthorization_required": "ESI connected, but one or more optional permissions are missing. Reconnect to authorize them.",
        "esi_status_disconnected_detail": "ESI disconnected or expired. Last error: {error}",
        "esi_reconnecting": "Reconnecting ESI for {name}...",
        "navigation_hybrid_enabled_warning": "Hybrid route used {gates} stargate(s) and {ansiblex} Ansiblex connection(s). Change this in Travel mode / the planner gear.",
    },
    "pt-BR": {
        "preview_hotkey_capture_prompt": "Pressione a tecla de atalho desejada",
        "preview_hotkey_dialog_title": "Definir atalho direto",
        "preview_hotkey_dialog_message": "Pressione o atalho direto de {character}. Delete ou Backspace remove o atalho.",
        "preview_visibility_group": "Visibilidade",
        "preview_geometry_group": "Posição, tamanho e zoom",
        "preview_direct_hotkey_group": "Atalho direto",
        "preview_appearance_group": "Opacidade e borda",
        "preview_watchdog_detail": "Desativado por padrão. Habilite somente se as miniaturas DWM desaparecerem ocasionalmente. A função recria previews ausentes e pode causar uma breve atualização visual.",
        "esi_reconnect_character": "Reconectar ESI",
        "esi_status_none": "Nenhum personagem ESI selecionado.",
        "esi_status_complete": "ESI conectado com todas as permissões usadas pelo PEARL.",
        "esi_status_reauthorization_required": "ESI conectado, mas faltam uma ou mais permissões opcionais. Reconecte para autorizá-las.",
        "esi_status_disconnected_detail": "ESI desconectado ou expirado. Último erro: {error}",
        "esi_reconnecting": "Reconectando o ESI de {name}...",
        "navigation_hybrid_enabled_warning": "A rota híbrida usou {gates} stargate(s) e {ansiblex} conexão(ões) Ansiblex. Altere isso em Modo de viagem / engrenagem do planejador.",
    },
}
for _lang, _values in _PEARL_V049_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V049_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V049_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_PEARL_V0410_TRANSLATIONS = {
    "en": {
        "navigation_shortest_route": "Shortest route",
        "map_quick_gate_active": "Quick route (active character)",
        "map_quick_jump_saved": "Quick jump using saved presets",
        "disable_windows_alert_balloons": "Do not show Windows notifications for market/Intel alerts",
        "pharolux_find": "Find accessible Pharolux and send cyno character",
        "pharolux_find_short": "Find accessible Pharolux",
        "pharolux_scope_required": "Reconnect the cyno character with structure search permissions before finding Pharolux beacons.",
        "pharolux_searching": "Searching accessible Pharolux beacons...",
        "pharolux_none_found": "No accessible Pharolux beacon was found for the selected cyno character.",
        "pharolux_choose_title": "Accessible Pharolux",
        "pharolux_choose_label": "Choose the beacon to send to the cyno character:",
        "pharolux_sent": "Destination sent to {character}: Pharolux in {system}.",
    },
    "pt-BR": {
        "navigation_shortest_route": "Menor rota",
        "map_quick_gate_active": "Calcular rota rápida (personagem ativo)",
        "map_quick_jump_saved": "Calcular jump rápido com as predefinições salvas",
        "disable_windows_alert_balloons": "Não mostrar notificações do Windows para alertas de mercado/Intel",
        "pharolux_find": "Encontrar Pharolux acessível e enviar ao personagem de cyno",
        "pharolux_find_short": "Encontrar Pharolux acessível",
        "pharolux_scope_required": "Reconecte o personagem de cyno com as permissões de busca de estruturas antes de procurar Pharolux.",
        "pharolux_searching": "Procurando Pharolux acessíveis...",
        "pharolux_none_found": "Nenhum Pharolux acessível foi encontrado para o personagem de cyno selecionado.",
        "pharolux_choose_title": "Pharolux acessíveis",
        "pharolux_choose_label": "Escolha o beacon que será enviado ao personagem de cyno:",
        "pharolux_sent": "Destino enviado para {character}: Pharolux em {system}.",
    },
}
for _lang, _values in _PEARL_V0410_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V0410_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V0410_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_PEARL_V0411_TRANSLATIONS = {
    "en": {
        "sound_fart": "Fart",
        "preview_toggle_hotkey_short": "Show/hide hotkey:",
        "pharolux_route_hint": "Pharolux route option: {beacon} in {system}, {distance} gate(s) from cyno waypoint {waypoint}.",
        "pharolux_route_options_found": "{count} accessible Pharolux option(s) were highlighted near the cyno waypoints.",
        "map_pharolux_tooltip": "Accessible Pharolux: {name}\nNear cyno waypoint {waypoint}: {distance} gate(s)",
    },
    "pt-BR": {
        "sound_fart": "Fart",
        "preview_toggle_hotkey_short": "Atalho mostrar/ocultar:",
        "pharolux_route_hint": "Opção de rota Pharolux: {beacon} em {system}, a {distance} gate(s) do waypoint de cyno {waypoint}.",
        "pharolux_route_options_found": "{count} opção(ões) de Pharolux acessível foram destacadas perto dos waypoints do cyno.",
        "map_pharolux_tooltip": "Pharolux acessível: {name}\nPróximo do waypoint de cyno {waypoint}: {distance} gate(s)",
    },
}
for _lang, _values in _PEARL_V0411_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V0411_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V0411_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_PEARL_V0412_TRANSLATIONS = {
    "en": {
        "sound_coin_insert": "Coin Insert",
        "sound_quick_adventure": "Quick Adventure",
        "sound_twenty_minutes": "20 Minutes Adventure",
        "sound_stay_calm": "Stay Calm",
        "escalation_alarm_group": "Escalation expiration alarms",
        "escalation_alarm_enabled": "Enable expiration alarms for active escalations",
        "escalation_alarm_warning": "First warning:",
        "escalation_alarm_urgent": "Urgent warning:",
        "minutes_suffix": " min",
        "mute": "Mute",
        "escalation_alarm_status": "Escalation in {system}: approximately {minutes} minute(s) remaining.",
        "intel_extras_tooltip": "Additional Intel options",
        "fleet_spike_title": "Additional Intel trigger",
        "fleet_spike_enabled": "Enable regional fleet-count trigger",
        "fleet_spike_minimum": "Minimum reported number:",
        "fleet_spike_hint": "Monitors {region}. A matching fleet-count message can alert only once per Intel cooldown period.",
        "fleet_spike_alert": "Stay calm: {system} reported approximately {count} pilots.",
        "preview_other_windows": "Open external window",
    },
    "pt-BR": {
        "sound_coin_insert": "Coin Insert",
        "sound_quick_adventure": "Quick Adventure",
        "sound_twenty_minutes": "20 Minutes Adventure",
        "sound_stay_calm": "Stay Calm",
        "escalation_alarm_group": "Alarmes de expiração das escalations",
        "escalation_alarm_enabled": "Ativar alarmes de expiração das escalations ativas",
        "escalation_alarm_warning": "Primeiro aviso:",
        "escalation_alarm_urgent": "Aviso urgente:",
        "minutes_suffix": " min",
        "mute": "Mutar",
        "escalation_alarm_status": "Escalation em {system}: aproximadamente {minutes} minuto(s) restantes.",
        "intel_extras_tooltip": "Opções adicionais do Intel",
        "fleet_spike_title": "Trigger adicional do Intel",
        "fleet_spike_enabled": "Ativar trigger regional de quantidade de pilotos",
        "fleet_spike_minimum": "Número mínimo anunciado:",
        "fleet_spike_hint": "Monitora {region}. Uma mensagem de quantidade de pilotos só pode alertar uma vez durante o intervalo mínimo do Intel.",
        "fleet_spike_alert": "Stay calm: aproximadamente {count} pilotos anunciados em {system}.",
        "preview_other_windows": "Abrir janela externa",
    },
}
for _lang, _values in _PEARL_V0412_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V0412_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V0412_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V0413_TRANSLATIONS = {
    "en": {
        "navigation_send_black_ops": "Send Black Ops route",
        "navigation_send_cyno": "Send cyno route",
        "navigation_black_ops_route": "Black Ops route",
        "navigation_cyno_route": "Cyno logistics route",
        "map_jump_range_menu": "Show jump-range distance",
        "map_accumulate_jump_ranges": "Accumulate jump simulations",
        "map_clear_jump_ranges": "Clear jump simulations",
        "map_layer_jump_range": "Jump-range simulations",
        "map_jump_range_tooltip": "Jump range from {origin}\n{profile} · JDC {jdc} · {range} LY",
        "map_route_legend_text": "Cyan/gold: jump-ship route. Purple: the cyno travels independently by gates/Ansiblex to each jump waypoint. A bridge segment is valid only through an accessible Pharolux.",
        "map_pharolux_tooltip": "Accessible Pharolux: {name}\nHybrid alternative: {jump_from} → {system} ({light_years} LY)\nThen {system} → {waypoint} · {gates} gate(s) · {ansiblex} Ansiblex\nThe cyno uses the bridge only when the destination is an accessible Pharolux; otherwise it travels ahead by gates/Ansiblex.",
        "pharolux_route_options_found": "{count} Pharolux shortcut option(s) were highlighted for the Black Ops jump legs.",
    },
    "pt-BR": {
        "navigation_send_black_ops": "Enviar rota da Black Ops",
        "navigation_send_cyno": "Enviar rota do cyno",
        "navigation_black_ops_route": "Rota da Black Ops",
        "navigation_cyno_route": "Rota logística do cyno",
        "map_jump_range_menu": "Mostrar distância de alcance do jump",
        "map_accumulate_jump_ranges": "Acumular simulações de jump",
        "map_clear_jump_ranges": "Limpar simulações de jump",
        "map_layer_jump_range": "Simulações de alcance de jump",
        "map_jump_range_tooltip": "Alcance de jump a partir de {origin}\n{profile} · JDC {jdc} · {range} LY",
        "map_route_legend_text": "Ciano/dourado: rota da nave de jump. Roxo: o cyno viaja de forma independente por gates/Ansiblex até cada waypoint. Um trecho de bridge só é válido por um Pharolux acessível.",
        "map_pharolux_tooltip": "Pharolux acessível: {name}\nAlternativa híbrida: {jump_from} → {system} ({light_years} LY)\nDepois {system} → {waypoint} · {gates} gate(s) · {ansiblex} Ansiblex\nO cyno só usa a bridge quando o destino é um Pharolux acessível; sem ele, viaja antes por gates/Ansiblex.",
        "pharolux_route_options_found": "{count} opção(ões) de atalho por Pharolux foram destacadas para os trechos de jump da Black Ops.",
    },
}
for _lang, _values in _PEARL_V0413_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V0413_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V0413_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V0414_TRANSLATIONS = {
    "en": {
        "fleet_spike_region_mode": "Region source:",
        "fleet_spike_region_current": "Current region of the active character",
        "fleet_spike_region_manual": "Choose region manually",
        "fleet_spike_manual_region": "Manual region:",
        "fleet_spike_region_unavailable": "region unavailable",
        "fleet_spike_hint": "Monitors {region}. A matching fleet-count message can alert only once per Intel cooldown period.",
        "navigation_use_pharolux": "Use Pharolux routes",
        "pharolux_warning_title": "Pharolux route warning",
        "pharolux_warning_body": "Warning! Using Pharolux beacons without visibility of the destination is dangerous. Be careful and, whenever possible, bridge your cyno ship first before jumping the others. Read the destination carefully so you do not jump to the wrong Pharolux.",
        "navigation_send_route": "Send route",
        "navigation_send_ship_route": "Send {ship} route",
        "navigation_send_ship_and_cyno": "Send {ship} and cyno routes",
        "navigation_route_role": "route",
        "navigation_cyno_role": "cyno",
        "map_layer_pharolux": "Show Pharolux",
        "map_pharolux_active_tooltip": "Accessible Pharolux: {name} in {system}",
        "map_cyno_bridge_tooltip": "Cyno support: {start} → {end}\nThis bridge is valid only through an accessible Pharolux. Without one, the cyno must travel ahead by gates/Ansiblex and light the cyno first.",
        "battle_blues": "Blues",
        "battle_reds": "Reds",
        "battle_side_summary": "{count} loss(es) · {isk} lost",
        "battle_overall_summary": "Blues: {blue_count} loss(es), {blue_isk} · Reds: {red_count} loss(es), {red_isk}",
        "battle_loss_tooltip": "Estimated loss: {isk}",
    },
    "pt-BR": {
        "fleet_spike_region_mode": "Origem da região:",
        "fleet_spike_region_current": "Região atual do personagem ativo",
        "fleet_spike_region_manual": "Escolher região manualmente",
        "fleet_spike_manual_region": "Região manual:",
        "fleet_spike_region_unavailable": "região indisponível",
        "fleet_spike_hint": "Monitora {region}. Uma mensagem de quantidade de pilotos só pode alertar uma vez durante o intervalo mínimo do Intel.",
        "navigation_use_pharolux": "Usar Rotas de Pharolux",
        "pharolux_warning_title": "Atenção ao usar Pharolux",
        "pharolux_warning_body": "Atenção! Usar os Pharolux sem ter visão do local de destino é perigoso, tenha cuidado e, se possível, faça pontes para sua nave de cyno antes de pular as demais! Leia atentamente para não pular no Pharolux errado.",
        "navigation_send_route": "Enviar rota",
        "navigation_send_ship_route": "Enviar rota da {ship}",
        "navigation_send_ship_and_cyno": "Enviar rotas da {ship} e do cyno",
        "navigation_route_role": "rota",
        "navigation_cyno_role": "cyno",
        "map_layer_pharolux": "Mostrar Pharolux",
        "map_pharolux_active_tooltip": "Pharolux acessível: {name} em {system}",
        "map_cyno_bridge_tooltip": "Suporte do cyno: {start} → {end}\nEsta bridge só é válida por um Pharolux acessível. Sem ele, o cyno precisa viajar antes por gates/Ansiblex e acender o cyno primeiro.",
        "battle_blues": "Blues",
        "battle_reds": "Reds",
        "battle_side_summary": "{count} perda(s) · {isk} perdidos",
        "battle_overall_summary": "Blues: {blue_count} perda(s), {blue_isk} · Reds: {red_count} perda(s), {red_isk}",
        "battle_loss_tooltip": "Perda estimada: {isk}",
    },
}
for _lang, _values in _PEARL_V0414_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V0414_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V0414_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V050_TRANSLATIONS = {
    "en": {
        "map_remove_jump_distances": "Remove jump distances",
        "navigation_point_a_compact": "Origin",
        "navigation_point_b_compact": "Destination",
        "navigation_route_mode_compact": "Mode",
        "timers_stop": "Stop",
        "timers_overlay_detach": "Detach timer",
        "timers_overlay_attach": "Hide floating timer",
        "timers_overlay_settings": "Floating timer settings",
        "timers_overlay_opacity": "Background opacity:",
        "timers_overlay_always_on_top": "Keep timer above other windows",
        "timers_overlay_show_handles": "Show move and resize anchors",
        "timers_overlay_reset": "Reset floating timer window",
        "timers_overlay_move": "•••  MOVE TIMER  •••",
    },
    "pt-BR": {
        "map_remove_jump_distances": "Remover distâncias de jump",
        "navigation_point_a_compact": "Origem",
        "navigation_point_b_compact": "Destino",
        "navigation_route_mode_compact": "Modo",
        "timers_stop": "Parar",
        "timers_overlay_detach": "Destacar timer",
        "timers_overlay_attach": "Ocultar timer destacado",
        "timers_overlay_settings": "Opções do timer destacado",
        "timers_overlay_opacity": "Opacidade do fundo:",
        "timers_overlay_always_on_top": "Manter o timer por cima das janelas",
        "timers_overlay_show_handles": "Mostrar âncoras de mover e redimensionar",
        "timers_overlay_reset": "Restaurar janela do timer",
        "timers_overlay_move": "•••  MOVER TIMER  •••",
    },
}
for _lang, _values in _PEARL_V050_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V050_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V050_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_V051_TRANSLATIONS = {
    "en": {
        "navigation_cyno_route": "Cyno logistics route",
        "navigation_cyno_route_unavailable": "Cyno route unavailable: the cyno ship cannot follow a jump-drive leg. It must reach each jump destination by gates/Ansiblex first, or use a valid Pharolux shortcut.",
        "navigation_cyno_route_invalid_send": "Routes were not sent because the cyno logistics route is incomplete.",
        "navigation_calculated_cyno_unavailable": "Jump route calculated, but the cyno logistics route is incomplete.",
        "map_route_legend_text": "Cyan/gold: jump-ship route. Purple: the cyno travels independently by gates/Ansiblex to each jump waypoint. A purple bridge segment is valid only when a usable Pharolux shortcut was selected.",
        "map_cyno_bridge_tooltip": "Pharolux cyno shortcut: {start} → {end}\nThis bridge segment is valid because the destination is an accessible Pharolux. Without a Pharolux, the cyno must travel ahead by gates/Ansiblex and light the cyno before the jump ship moves.",
        "map_cyno_travel_tooltip": "Cyno logistics: {start} → {end} by {travel}\nThe cyno travels ahead independently and must light the cyno at the next jump destination before the jump ship or conduit group moves.",
        "route_step_bridge": "PHAROLUX BRIDGE",
    },
    "pt-BR": {
        "navigation_cyno_route": "Rota logística do cyno",
        "navigation_cyno_route_unavailable": "Rota do cyno indisponível: a nave de cyno não acompanha um trecho de jump. Ela precisa chegar antes a cada destino por gates/Ansiblex ou usar um atalho Pharolux válido.",
        "navigation_cyno_route_invalid_send": "As rotas não foram enviadas porque a rota logística do cyno está incompleta.",
        "navigation_calculated_cyno_unavailable": "A rota de jump foi calculada, mas a rota logística do cyno está incompleta.",
        "map_route_legend_text": "Ciano/dourado: rota da nave de jump. Roxo: o cyno viaja de forma independente por gates/Ansiblex até cada waypoint de jump. Um trecho roxo de bridge só é válido quando um atalho Pharolux utilizável foi selecionado.",
        "map_cyno_bridge_tooltip": "Atalho Pharolux do cyno: {start} → {end}\nEste trecho de bridge é válido porque o destino possui um Pharolux acessível. Sem Pharolux, o cyno precisa viajar antes por gates/Ansiblex e acender o cyno antes da nave de jump se mover.",
        "map_cyno_travel_tooltip": "Logística do cyno: {start} → {end} por {travel}\nO cyno viaja antes de forma independente e precisa acender o cyno no próximo destino de jump antes da nave ou do grupo de conduit se mover.",
        "route_step_bridge": "BRIDGE PHAROLUX",
    },
}
for _lang, _values in _PEARL_V051_TRANSLATIONS.items():
    TRANSLATIONS.setdefault(_lang, {}).update(_values)
EN.update(_PEARL_V051_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_V051_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_052_TRANSLATIONS = {
    "en": {
        "map_layer_all_pharolux": "Show all discovered Pharolux",
        "map_all_pharolux_tooltip": "Discovered Pharolux: {name} in {system}",
        "pharolux_choose_route_label": "Choose the route-aware beacon to send to the cyno character:",
        "pharolux_choice_route": "{system} — {name} · to {waypoint}: {steps} step(s), {ansiblex} Ansiblex · saves {saved} step(s)",
        "pharolux_choice_plain": "{system} — {name}",
        "pharolux_cached_ready": "Loaded {count} cached Pharolux beacon(s); refreshing ESI in the background.",
    },
    "pt-BR": {
        "map_layer_all_pharolux": "Mostrar todos os Pharolux encontrados",
        "map_all_pharolux_tooltip": "Pharolux encontrado: {name} em {system}",
        "pharolux_choose_route_label": "Escolha o Pharolux útil para a rota e envie ao personagem de cyno:",
        "pharolux_choice_route": "{system} — {name} · até {waypoint}: {steps} passo(s), {ansiblex} Ansiblex · reduz {saved} passo(s)",
        "pharolux_choice_plain": "{system} — {name}",
        "pharolux_cached_ready": "{count} Pharolux carregado(s) do cache; o ESI será atualizado em segundo plano.",
    },
}
for _language, _values in _PEARL_052_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_052_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_052_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_053_TRANSLATIONS = {
    "en": {
        "pharolux_waypoint_distance": "Distance from Pharolux to cyno waypoints:",
        "map_route_legend_text": "Cyan/gold: jump-ship route. Purple: the cyno travels independently to each jump waypoint. A Black Ops/Titan bridge may send the cyno to a discovered Pharolux, followed by the configured gate/Ansiblex distance to the real waypoint.",
        "map_cyno_bridge_tooltip": "Pharolux bridge for the cyno: {start} → {end}\nThe Black Ops/Titan remains at the bridge origin while the cyno is sent to this discovered Pharolux. The cyno then travels to the real waypoint and lights the cyno before the jump ship moves.",
    },
    "pt-BR": {
        "pharolux_waypoint_distance": "Distância do Pharolux aos waypoints do cyno:",
        "map_route_legend_text": "Ciano/dourado: rota da nave de jump. Roxo: o cyno viaja separadamente até cada waypoint de jump. Uma Black Ops/Titan pode enviar o cyno por bridge até um Pharolux encontrado e ele completa até o waypoint real pela distância configurada de gates/Ansiblex.",
        "map_cyno_bridge_tooltip": "Bridge de Pharolux para o cyno: {start} → {end}\nA Black Ops/Titan permanece na origem da ponte enquanto envia o cyno para este Pharolux encontrado. Depois o cyno segue até o waypoint real e acende o cyno antes da nave de jump se mover.",
    },
}
for _language, _values in _PEARL_053_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_053_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_053_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_054_TRANSLATIONS = {
    "en": {
        "map_layer_all_pharolux": "Show accessible Pharolux",
        "map_all_pharolux_tooltip": "Accessible Pharolux: {name} in {system}",
        "edit_escalation_timer_title": "Edit escalation timer",
        "edit_escalation_timer_confirm": "This escalation currently has {remaining} remaining. Do you want to change its timer?",
        "edit_escalation_timer_prompt": "New time remaining (example: 19hrs):",
        "edit_escalation_timer_tooltip": "Double-click to change the remaining time.",
    },
    "pt-BR": {
        "map_layer_all_pharolux": "Mostrar Pharolux permitidos",
        "map_all_pharolux_tooltip": "Pharolux permitido: {name} em {system}",
        "edit_escalation_timer_title": "Modificar timer da escalation",
        "edit_escalation_timer_confirm": "Esta escalation tem atualmente {remaining} restantes. Deseja modificar o timer?",
        "edit_escalation_timer_prompt": "Novo tempo restante (exemplo: 19hrs):",
        "edit_escalation_timer_tooltip": "Clique duas vezes para modificar o tempo restante.",
    },
}
for _language, _values in _PEARL_054_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_054_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_054_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)


_PEARL_055_TRANSLATIONS = {
    "en": {
        "reset_fuel_investments": "Reset fuel investment",
        "remove_selected_escalations": "Remove selected",
        "manual_system_choice_title": "Choose solar system",
        "manual_system_choice_label": "More than one system matches {token}. Choose the correct one:",
        "escalation_profit_title": "Complete escalation",
        "escalation_profit_prompt": "Profit from this escalation in {system}? (millions of ISK)",
        "set_destination_active_character": "Set destination for {character}",
        "set_destination_choose_character": "Choose character…",
        "complete_escalation_action": "Mark as completed",
        "remove_selected_title": "Remove selected escalations",
        "remove_selected_body": "Remove the {count} selected escalation(s)?",
        "reset_fuel_investments_title": "Reset fuel investment",
        "reset_fuel_investments_body": "Reset all pending and recorded fuel investment values?",
        "prioritize_expiring_escalations": "Prioritize escalations below 2 hours",
        "show_full_escalation_route": "Show full route on map",
        "show_full_escalation_route_help": "Off by default: the map shows only the current leg. When the conduit ship reaches the current escalation, PEARL advances to the next leg and sends the new route to the configured characters. Enable this to display every leg at once; route delivery to EVE remains sequential.",
        "show_full_escalation_route_help_title": "How sequential escalation routes work",
        "show_full_escalation_route_help_open": "Open route help",
        "map_follow_force_zoom": "Zoom to the active client's region",
        "reset_fuel_consumption": "Reset fuel consumption",
        "fuel_consumption_reset": "Fuel consumption for {ship} was restored to the calculated default.",
        "map_choose_destination_character": "Choose character…",
        "map_complete_escalation_here": "Complete escalation here",
    },
    "pt-BR": {
        "reset_fuel_investments": "Resetar investimento em combustível",
        "remove_selected_escalations": "Apagar selecionadas",
        "manual_system_choice_title": "Escolher sistema solar",
        "manual_system_choice_label": "Mais de um sistema corresponde a {token}. Escolha o correto:",
        "escalation_profit_title": "Concluir escalation",
        "escalation_profit_prompt": "Lucro desta escalation em {system}? (milhões de ISK)",
        "set_destination_active_character": "Selecionar destino para {character}",
        "set_destination_choose_character": "Escolher personagem…",
        "complete_escalation_action": "Marcar como concluída",
        "remove_selected_title": "Apagar escalations selecionadas",
        "remove_selected_body": "Apagar as {count} escalation(s) selecionada(s)?",
        "reset_fuel_investments_title": "Resetar investimento em combustível",
        "reset_fuel_investments_body": "Resetar todos os investimentos pendentes e registrados em combustível?",
        "prioritize_expiring_escalations": "Priorizar escalations abaixo de 2 horas",
        "show_full_escalation_route": "Mostrar rota completa no mapa",
        "show_full_escalation_route_help": "Desmarcada por padrão: o mapa mostra somente o trecho atual. Quando a nave de conduit chega à escalation atual, o PEARL avança para o próximo trecho e envia a nova rota aos personagens configurados. Marque para exibir todos os trechos de uma vez; o envio ao EVE continua sequencial.",
        "show_full_escalation_route_help_title": "Como funciona a rota sequencial de escalations",
        "show_full_escalation_route_help_open": "Abrir ajuda da rota",
        "map_follow_force_zoom": "Aplicar zoom na região do cliente ativo",
        "reset_fuel_consumption": "Resetar consumo de combustível",
        "fuel_consumption_reset": "O consumo de combustível de {ship} voltou ao valor calculado automaticamente.",
        "map_choose_destination_character": "Escolher personagem…",
        "map_complete_escalation_here": "Concluir escalation neste local",
    },
}
for _language, _values in _PEARL_055_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_055_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_055_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_057_TRANSLATIONS = {
    "en": {
        "tab_teamwork_fc": "Teamwork FC",
        "teamwork_members_group": "Teamwork members",
        "teamwork_configure_members": "Configure members",
        "teamwork_configure_members_title": "Configure members / run",
        "teamwork_copy_payments": "Copy payments for Discord",
        "teamwork_payments_copied": "Copied!",
        "teamwork_payments_discord_title": "Teamwork FC — Payments",
        "teamwork_no_payments": "No pending payments.",
        "teamwork_payment_total": "Total",
        "teamwork_minimum_projection_short": "MIN. PENDING",
        "teamwork_member_name_placeholder": "Player name",
        "teamwork_aliases_placeholder": "Characters / alts, comma separated",
        "teamwork_add_member": "Add member",
        "teamwork_import_fleet": "Import current fleet from ESI",
        "teamwork_active": "Current",
        "teamwork_person": "Person",
        "teamwork_characters_aliases": "Characters / alts",
        "teamwork_settings": "Run settings",
        "teamwork_minimum_loot": "Minimum loot per 10/10 (M ISK):",
        "teamwork_default_payer": "Default buyer:",
        "teamwork_no_default_payer": "Choose per escalation",
        "teamwork_sync_escalations": "Sync open 10/10 list",
        "teamwork_hint": "Accounting is per person, not per character. Active members are used for the minimum projection. Each escalation keeps its own buyer and participant list.",
        "teamwork_escalations_group": "Teamwork run escalations",
        "teamwork_payer": "Buyer",
        "teamwork_participants": "Participants",
        "teamwork_participant_count": "{count} person(s)",
        "teamwork_participants_title": "Participants — {system}",
        "teamwork_participants_hint": "Select only the real people who participated in this escalation. Alts belonging to the same person must stay under that person's member record.",
        "teamwork_member_summary": "Member settlement summary",
        "teamwork_pay_now": "Final amount to pay",
        "teamwork_receive_reimbursement": "Final amount to receive",
        "teamwork_loot_share": "Loot share",
        "teamwork_final_participation": "Total participation cost",
        "teamwork_minimum_loot_share": "Minimum pending loot",
        "teamwork_minimum_result": "Minimum run result",
        "teamwork_payments": "Who pays whom",
        "teamwork_from": "From",
        "teamwork_to": "To",
        "teamwork_value": "Value",
        "teamwork_minimum_projection": "MIN. PENDING LOOT",
        "teamwork_status_active": "Pending",
        "teamwork_status_completed": "Completed",
        "teamwork_status_failed": "Failed",
        "teamwork_member_exists": "{name} is already linked to an existing person.",
        "teamwork_sync_result": "10/10 sync complete: {added} added, {updated} updated.",
        "teamwork_fleet_select_character": "Select one of your ESI characters that is currently in the fleet.",
        "teamwork_fleet_reconnect": "Reconnect {name} in ESI settings once to grant fleet-read access, then import again.",
        "teamwork_fleet_loading": "Reading the current fleet through ESI…",
        "teamwork_fleet_loaded": "Fleet imported: {count} characters, {added} new people, {matched} matched to saved people/alts.",
        "teamwork_fleet_failed": "Could not read the fleet through ESI: {error}",
        "cancel": "Cancel",
        "ok": "OK",
    },
    "pt-BR": {
        "tab_teamwork_fc": "Teamwork FC",
        "teamwork_members_group": "Membros da Teamwork",
        "teamwork_configure_members": "Configurar membros",
        "teamwork_configure_members_title": "Configurar membros / run",
        "teamwork_copy_payments": "Copiar pagamentos para Discord",
        "teamwork_payments_copied": "Copiado!",
        "teamwork_payments_discord_title": "Teamwork FC — Pagamentos",
        "teamwork_no_payments": "Nenhum pagamento pendente.",
        "teamwork_payment_total": "Total",
        "teamwork_minimum_projection_short": "MÍN. PEND.",
        "teamwork_member_name_placeholder": "Nome do jogador",
        "teamwork_aliases_placeholder": "Personagens / alts, separados por vírgula",
        "teamwork_add_member": "Adicionar membro",
        "teamwork_import_fleet": "Importar fleet atual pelo ESI",
        "teamwork_active": "Atual",
        "teamwork_person": "Pessoa",
        "teamwork_characters_aliases": "Personagens / alts",
        "teamwork_settings": "Configurações da run",
        "teamwork_minimum_loot": "Loot mínimo por 10/10 (M ISK):",
        "teamwork_default_payer": "Comprador padrão:",
        "teamwork_no_default_payer": "Escolher por escalation",
        "teamwork_sync_escalations": "Sincronizar lista de 10/10",
        "teamwork_hint": "A divisão é por pessoa, não por personagem. Os membros marcados como atuais entram na projeção mínima. Cada escalation mantém seu próprio comprador e sua própria lista de participantes.",
        "teamwork_escalations_group": "Escalations da run Teamwork",
        "teamwork_payer": "Comprador",
        "teamwork_participants": "Participantes",
        "teamwork_participant_count": "{count} pessoa(s)",
        "teamwork_participants_title": "Participantes — {system}",
        "teamwork_participants_hint": "Marque somente as pessoas reais que participaram desta escalation. Alts da mesma pessoa devem permanecer vinculados ao cadastro daquele jogador.",
        "teamwork_member_summary": "Resumo de acerto por membro",
        "teamwork_pay_now": "Deve pagar no final",
        "teamwork_receive_reimbursement": "A receber no acerto",
        "teamwork_loot_share": "Parte do loot",
        "teamwork_final_participation": "Custo total de participação",
        "teamwork_minimum_loot_share": "Loot mínimo pendente",
        "teamwork_minimum_result": "Resultado mínimo da run",
        "teamwork_payments": "Quem paga para quem",
        "teamwork_from": "Quem paga",
        "teamwork_to": "Para quem",
        "teamwork_value": "Valor",
        "teamwork_minimum_projection": "LOOT MÍN. PENDENTE",
        "teamwork_status_active": "Pendente",
        "teamwork_status_completed": "Concluída",
        "teamwork_status_failed": "Falhou",
        "teamwork_member_exists": "{name} já está vinculado a uma pessoa existente.",
        "teamwork_sync_result": "Sincronização das 10/10 concluída: {added} adicionada(s), {updated} atualizada(s).",
        "teamwork_fleet_select_character": "Selecione um dos seus personagens ESI que esteja atualmente na fleet.",
        "teamwork_fleet_reconnect": "Reconecte {name} uma vez nas configurações ESI para liberar a leitura da fleet e tente importar novamente.",
        "teamwork_fleet_loading": "Lendo a fleet atual pelo ESI…",
        "teamwork_fleet_loaded": "Fleet importada: {count} personagens, {added} nova(s) pessoa(s), {matched} associado(s) a pessoas/alts já salvos.",
        "teamwork_fleet_failed": "Não foi possível ler a fleet pelo ESI: {error}",
        "cancel": "Cancelar",
        "ok": "OK",
    },
}
for _language, _values in _PEARL_057_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_057_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_057_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_059_TRANSLATIONS = {
    "en": {
        "teamwork_finish_run": "Finish run",
        "teamwork_history": "Run history / loot sales",
        "teamwork_no_run_to_finish": "There is no Teamwork run to archive.",
        "teamwork_finish_with_pending": "There are {count} pending escalation(s). Archive the run anyway?",
        "teamwork_run_name": "Run name:",
        "teamwork_run_archived": "{name} was archived. The live run was reset and an automatic ledger backup was preserved.",
        "teamwork_ledger_error": "Teamwork ledger operation failed:\n{error}",
        "teamwork_history_title": "Teamwork FC — Run history and loot settlement",
        "teamwork_history_refresh": "Refresh",
        "teamwork_export_history": "Export history",
        "teamwork_history_pending_runs": "Unsettled runs: {count}",
        "teamwork_history_date": "Closed",
        "teamwork_history_run": "Run",
        "teamwork_history_escalations": "10/10s",
        "teamwork_history_investment": "Investment",
        "teamwork_history_recorded_loot": "Recorded loot",
        "teamwork_history_status": "Status",
        "teamwork_history_sale": "Net sale",
        "teamwork_ledger_pending": "Awaiting sale",
        "teamwork_ledger_settled": "Paid",
        "teamwork_sale_group": "Actual loot sale settlement",
        "teamwork_net_sale": "Actual net ISK sold:",
        "teamwork_calculate_sale": "Calculate split",
        "teamwork_copy_sale": "Copy payouts",
        "teamwork_settle_sale": "Mark batch as paid",
        "teamwork_settle_sale_confirm": "Mark {count} run(s) as paid using a net sale of {value}? A backup is created before the ledger changes.",
        "teamwork_sale_settled": "{count} run(s) were marked as paid. They remain in history and the unsettled pool is now reset for those runs.",
        "teamwork_sale_distribution": "Teamwork FC — Actual loot sale payouts",
        "teamwork_no_sale_preview": "No loot sale payout calculated.",
        "teamwork_sale_estimated_loot": "Loot weight",
        "teamwork_sale_estimated_profit": "Recorded profit",
        "teamwork_sale_percent": "% of loot",
        "teamwork_sale_payout": "Actual payout",
        "teamwork_sale_actual_profit": "Actual profit",
        "teamwork_history_exported": "History exported to {path}",
    },
    "pt-BR": {
        "teamwork_finish_run": "Finalizar run",
        "teamwork_history": "Histórico / venda do loot",
        "teamwork_no_run_to_finish": "Não há uma run Teamwork para arquivar.",
        "teamwork_finish_with_pending": "Ainda existem {count} escalation(s) pendente(s). Arquivar a run mesmo assim?",
        "teamwork_run_name": "Nome da run:",
        "teamwork_run_archived": "{name} foi arquivada. A run atual foi zerada e um backup automático do histórico foi preservado.",
        "teamwork_ledger_error": "Falha ao acessar o histórico da Teamwork:\n{error}",
        "teamwork_history_title": "Teamwork FC — Histórico de runs e acerto do loot",
        "teamwork_history_refresh": "Atualizar",
        "teamwork_export_history": "Exportar histórico",
        "teamwork_history_pending_runs": "Runs aguardando venda: {count}",
        "teamwork_history_date": "Finalizada",
        "teamwork_history_run": "Run",
        "teamwork_history_escalations": "10/10s",
        "teamwork_history_investment": "Investimento",
        "teamwork_history_recorded_loot": "Loot registrado",
        "teamwork_history_status": "Status",
        "teamwork_history_sale": "Venda líquida",
        "teamwork_ledger_pending": "Aguardando venda",
        "teamwork_ledger_settled": "Pago",
        "teamwork_sale_group": "Acerto pela venda real do loot",
        "teamwork_net_sale": "ISK líquido real da venda:",
        "teamwork_calculate_sale": "Calcular divisão",
        "teamwork_copy_sale": "Copiar pagamentos",
        "teamwork_settle_sale": "Marcar lote como pago",
        "teamwork_settle_sale_confirm": "Marcar {count} run(s) como pagas usando a venda líquida de {value}? Um backup é criado antes de alterar o histórico.",
        "teamwork_sale_settled": "{count} run(s) foram marcadas como pagas. Elas continuam no histórico e saíram do lote pendente.",
        "teamwork_sale_distribution": "Teamwork FC — Pagamentos reais da venda do loot",
        "teamwork_no_sale_preview": "Nenhuma divisão da venda foi calculada.",
        "teamwork_sale_estimated_loot": "Peso no loot",
        "teamwork_sale_estimated_profit": "Lucro registrado",
        "teamwork_sale_percent": "% do loot",
        "teamwork_sale_payout": "Pagamento real",
        "teamwork_sale_actual_profit": "Lucro real",
        "teamwork_history_exported": "Histórico exportado para {path}",
    },
}
for _language, _values in _PEARL_059_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_059_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_059_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_060_TRANSLATIONS = {
    "en": {
        "update_title": "PEARL updates",
        "update_auto_check": "Check for updates automatically",
        "update_installed_version": "Installed: {version}",
        "update_latest_version": "Latest: {version}",
        "update_check_now": "Check now",
        "update_check_tooltip": "Checks the official public GitHub Releases page. PEARL never downloads or runs update files automatically.",
        "update_checking": "Checking GitHub for PEARL updates…",
        "update_available_title": "New version available",
        "update_available_body": "PEARL {latest} is available.\nYou are using PEARL {current}.\n\nOpen the official GitHub Release to download PEARL.exe?",
        "update_available_status": "PEARL {version} is available.",
        "update_open_release": "Open download page",
        "update_current": "PEARL {version} is already up to date.",
        "update_no_standard_release": "No stable GitHub Release using the vX.Y.Z tag format was found yet.",
        "update_failed_short": "Could not check for PEARL updates.",
        "update_failed": "Could not check GitHub for updates:\n{error}",
    },
    "pt-BR": {
        "update_title": "Atualizações do PEARL",
        "update_auto_check": "Verificar atualizações automaticamente",
        "update_installed_version": "Instalada: {version}",
        "update_latest_version": "Última: {version}",
        "update_check_now": "Verificar agora",
        "update_check_tooltip": "Consulta as Releases públicas oficiais do GitHub. O PEARL nunca baixa nem executa arquivos de atualização automaticamente.",
        "update_checking": "Verificando atualizações do PEARL no GitHub…",
        "update_available_title": "Nova versão disponível",
        "update_available_body": "PEARL {latest} está disponível.\nVocê está usando PEARL {current}.\n\nAbrir a Release oficial do GitHub para baixar o PEARL.exe?",
        "update_available_status": "PEARL {version} está disponível.",
        "update_open_release": "Abrir página de download",
        "update_current": "PEARL {version} já está atualizado.",
        "update_no_standard_release": "Ainda não existe uma Release estável no GitHub usando o padrão de tag vX.Y.Z.",
        "update_failed_short": "Não foi possível verificar atualizações do PEARL.",
        "update_failed": "Não foi possível verificar atualizações no GitHub:\n{error}",
    },
}
for _language, _values in _PEARL_060_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_060_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_060_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_061_TRANSLATIONS = {
    "en": {
        "teamwork_import_history": "Import history",
        "teamwork_clear_history": "Clear history",
        "teamwork_clear_history_body": "Clear the current Teamwork history? A full backup is created first and the automatic monthly archives are kept.",
        "teamwork_history_imported": "History imported: {runs} new run(s), {settlements} new settlement(s).",
        "teamwork_history_cleared": "Current history cleared. Backup: {backup}",
        "teamwork_history_no_backup": "no previous file",
    },
    "pt-BR": {
        "teamwork_import_history": "Importar histórico",
        "teamwork_clear_history": "Limpar histórico",
        "teamwork_clear_history_body": "Limpar o histórico atual da Teamwork? Um backup completo é criado antes e os arquivos mensais automáticos são preservados.",
        "teamwork_history_imported": "Histórico importado: {runs} nova(s) run(s), {settlements} novo(s) acerto(s).",
        "teamwork_history_cleared": "Histórico atual limpo. Backup: {backup}",
        "teamwork_history_no_backup": "nenhum arquivo anterior",
    },
}
for _language, _values in _PEARL_061_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_061_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_061_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_062_TRANSLATIONS = {
    "en": {
        "ansiblex_refresh_running": "Refreshing Ansiblex data…",
        "audio_filter": "WAV audio (*.wav)",
        "help_monitor_body": "1. PEARL automatically tries to find the EVE Chatlogs folder.\n2. Mark one or more chat channels to monitor.\n3. Choose a sound for each channel, classic, money, siren, or your own .wav.\n4. Click Start monitoring.\n5. Only messages written after monitoring starts can trigger alerts.\n\nPublic map data is requested on first use. If you skip it, the Regions tab remains empty until you download it under Advanced data options.",
        "history_state_ready": "Acquire {system}",
        "history_state_in_progress": "{system} — In progress",
        "history_state_completed": "{system} — Completed",
        "history_state_failed": "{system} — Failed",
        "local_record_toast": "Item moved to My Escalations — PEARL does not send messages to the seller!",
        "navigation_hybrid_enabled_warning": "Hybrid route used {gates} stargate(s) and {ansiblex} Ansiblex connection(s). Change this in Travel mode / the planner gear.",
        "map_pharolux_tooltip": "Accessible Pharolux: {name}\nHybrid alternative: {jump_from} → {system} ({light_years} LY)\nThen {system} → {waypoint} · {gates} gate(s) · {ansiblex} Ansiblex\nThe cyno uses the bridge only when the destination is an accessible Pharolux; otherwise it travels ahead by gates/Ansiblex.",
        "map_follow_force_zoom": "Zoom to the active client's region",
    },
    "pt-BR": {
        "ansiblex_refresh_running": "Atualizando dados Ansiblex…",
        "audio_filter": "Áudio WAV (*.wav)",
        "help_monitor_body": "1. O PEARL tenta encontrar automaticamente a pasta Chatlogs do EVE.\n2. Marque um ou mais canais de chat para monitorar.\n3. Escolha um som para cada canal, clássico, dinheiro, sirene ou seu próprio .wav.\n4. Clique em Iniciar monitoramento.\n5. Apenas mensagens escritas depois do início do monitoramento podem gerar alerta.\n\nOs dados públicos do mapa são solicitados no primeiro uso. Se você ignorar, a aba Regiões ficará vazia até o download nas Opções avançadas de dados.",
        "history_state_ready": "Adquirir {system}",
        "history_state_in_progress": "{system} — Em progresso",
        "history_state_completed": "{system} — Concluída",
        "history_state_failed": "{system} — Falhou",
        "local_record_toast": "Item movido para Minhas Escalations — O PEARL não envia mensagens ao vendedor!",
        "navigation_hybrid_enabled_warning": "A rota híbrida usou {gates} stargate(s) e {ansiblex} conexão(ões) Ansiblex. Altere isso em Modo de viagem / engrenagem do planejador.",
        "map_pharolux_tooltip": "Pharolux acessível: {name}\nAlternativa híbrida: {jump_from} → {system} ({light_years} LY)\nDepois {system} → {waypoint} · {gates} gate(s) · {ansiblex} Ansiblex\nO cyno só usa a bridge quando o destino é um Pharolux acessível; sem ele, viaja antes por gates/Ansiblex.",
        "map_follow_force_zoom": "Aplicar zoom na região do cliente ativo",
    },
    "es": {
        "ansiblex_refresh_running": "Actualizando datos de Ansiblex…",
        "audio_filter": "Audio WAV (*.wav)",
        "help_monitor_body": "1. PEARL intenta encontrar automáticamente la carpeta Chatlogs de EVE.\n2. Marca uno o varios canales de chat para monitorear.\n3. Elige un sonido para cada canal, clásico, dinero, sirena o tu propio .wav.\n4. Haz clic en Iniciar monitoreo.\n5. Solo los mensajes escritos después del inicio pueden generar alertas.\n\nLos datos públicos del mapa se solicitan en el primer uso. Si los omites, la pestaña Regiones permanecerá vacía hasta descargarlos en Opciones avanzadas de datos.",
        "history_state_ready": "Adquirir {system}",
        "history_state_in_progress": "{system} — En curso",
        "history_state_completed": "{system} — Completada",
        "history_state_failed": "{system} — Fallida",
        "local_record_toast": "Elemento movido a Mis Escalations — PEARL no envía mensajes al vendedor.",
        "navigation_hybrid_enabled_warning": "La ruta híbrida usó {gates} stargate(s) y {ansiblex} conexión(es) Ansiblex. Cámbialo en Modo de viaje / el engranaje del planificador.",
        "map_pharolux_tooltip": "Pharolux accesible: {name}\nAlternativa híbrida: {jump_from} → {system} ({light_years} LY)\nDespués {system} → {waypoint} · {gates} gate(s) · {ansiblex} Ansiblex\nEl cyno usa el puente solo cuando el destino es un Pharolux accesible; de lo contrario, avanza por gates/Ansiblex.",
        "map_follow_force_zoom": "Aplicar zoom a la región del cliente activo",
    },
    "fr": {
        "ansiblex_refresh_running": "Actualisation des données Ansiblex…",
        "audio_filter": "Audio WAV (*.wav)",
        "help_monitor_body": "1. PEARL essaie de trouver automatiquement le dossier Chatlogs d'EVE.\n2. Cochez un ou plusieurs canaux à surveiller.\n3. Choisissez un son pour chaque canal, classique, argent, sirène ou votre propre fichier .wav.\n4. Cliquez sur Démarrer la surveillance.\n5. Seuls les messages écrits après le démarrage peuvent déclencher une alerte.\n\nLes données publiques de la carte sont proposées au premier lancement. Si vous les ignorez, l'onglet Régions restera vide jusqu'au téléchargement dans les options avancées.",
        "history_state_ready": "Acquérir {system}",
        "history_state_in_progress": "{system} — En cours",
        "history_state_completed": "{system} — Terminée",
        "history_state_failed": "{system} — Échec",
        "local_record_toast": "Élément déplacé vers Mes Escalations — PEARL n'envoie aucun message au vendeur !",
        "navigation_hybrid_enabled_warning": "La route hybride a utilisé {gates} stargate(s) et {ansiblex} connexion(s) Ansiblex. Modifiez ce réglage dans le mode Voyage / l'engrenage du planificateur.",
        "map_pharolux_tooltip": "Pharolux accessible : {name}\nAlternative hybride : {jump_from} → {system} ({light_years} LY)\nPuis {system} → {waypoint} · {gates} gate(s) · {ansiblex} Ansiblex\nLe cyno n'utilise le bridge que si la destination est un Pharolux accessible ; sinon il avance par gates/Ansiblex.",
        "map_follow_force_zoom": "Zoomer sur la région du client actif",
    },
    "de": {
        "ansiblex_refresh_running": "Ansiblex-Daten werden aktualisiert…",
        "audio_filter": "WAV-Audio (*.wav)",
        "help_monitor_body": "1. PEARL versucht automatisch den EVE-Chatlogs-Ordner zu finden.\n2. Markiere einen oder mehrere Chatkanäle zur Überwachung.\n3. Wähle für jeden Kanal einen Ton, klassisch, Geld, Sirene oder eine eigene .wav-Datei.\n4. Klicke auf Überwachung starten.\n5. Nur Nachrichten, die nach dem Start geschrieben wurden, können einen Alarm auslösen.\n\nDie öffentlichen Kartendaten werden beim ersten Start angeboten. Wenn du überspringst, bleibt der Reiter Regionen leer, bis du sie unter Erweiterte Datenoptionen herunterlädst.",
        "history_state_ready": "{system} erwerben",
        "history_state_in_progress": "{system} — In Bearbeitung",
        "history_state_completed": "{system} — Abgeschlossen",
        "history_state_failed": "{system} — Fehlgeschlagen",
        "local_record_toast": "Eintrag zu Meine Escalations verschoben — PEARL sendet dem Verkäufer keine Nachricht!",
        "navigation_hybrid_enabled_warning": "Die Hybridroute nutzte {gates} Stargate(s) und {ansiblex} Ansiblex-Verbindung(en). Ändere dies im Reisemodus / über das Zahnrad des Planers.",
        "map_pharolux_tooltip": "Erreichbarer Pharolux: {name}\nHybridalternative: {jump_from} → {system} ({light_years} LY)\nDann {system} → {waypoint} · {gates} Gate(s) · {ansiblex} Ansiblex\nDer Cyno nutzt die Bridge nur, wenn das Ziel ein erreichbarer Pharolux ist; andernfalls reist er über Gates/Ansiblex voraus.",
        "map_follow_force_zoom": "Auf die Region des aktiven Clients zoomen",
    },
    "it": {
        "ansiblex_refresh_running": "Aggiornamento dati Ansiblex…",
        "audio_filter": "Audio WAV (*.wav)",
        "help_monitor_body": "1. PEARL prova a trovare automaticamente la cartella Chatlogs di EVE.\n2. Seleziona uno o più canali chat da monitorare.\n3. Scegli un suono per ogni canale, classico, denaro, sirena o un tuo file .wav.\n4. Fai clic su Avvia monitoraggio.\n5. Solo i messaggi scritti dopo l'avvio possono generare avvisi.\n\nI dati pubblici della mappa vengono richiesti al primo utilizzo. Se li salti, la scheda Regioni resterà vuota fino al download nelle Opzioni avanzate dati.",
        "history_state_ready": "Acquisisci {system}",
        "history_state_in_progress": "{system} — In corso",
        "history_state_completed": "{system} — Completata",
        "history_state_failed": "{system} — Fallita",
        "local_record_toast": "Elemento spostato in Le mie Escalations — PEARL non invia messaggi al venditore!",
        "navigation_hybrid_enabled_warning": "La rotta ibrida ha usato {gates} stargate e {ansiblex} connessioni Ansiblex. Modifica questa opzione in Modalità viaggio / nell'ingranaggio del pianificatore.",
        "map_pharolux_tooltip": "Pharolux accessibile: {name}\nAlternativa ibrida: {jump_from} → {system} ({light_years} LY)\nPoi {system} → {waypoint} · {gates} gate · {ansiblex} Ansiblex\nIl cyno usa il bridge solo quando la destinazione è un Pharolux accessibile; altrimenti avanza tramite gate/Ansiblex.",
        "map_follow_force_zoom": "Applica zoom alla regione del client attivo",
    },
    "ru": {
        "ansiblex_refresh_running": "Обновление данных Ansiblex…",
        "audio_filter": "Аудио WAV (*.wav)",
        "help_monitor_body": "1. PEARL автоматически пытается найти папку Chatlogs EVE.\n2. Отметьте один или несколько чат-каналов для мониторинга.\n3. Выберите звук для каждого канала: классический, денежный, сирена или собственный файл .wav.\n4. Нажмите Начать мониторинг.\n5. Только сообщения, написанные после запуска, могут вызвать оповещение.\n\nПубличные данные карты предлагаются при первом запуске. Если пропустить загрузку, вкладка Регионы останется пустой до загрузки в расширенных параметрах.",
        "history_state_ready": "Получить {system}",
        "history_state_in_progress": "{system} — В процессе",
        "history_state_completed": "{system} — Завершена",
        "history_state_failed": "{system} — Неудача",
        "local_record_toast": "Запись перемещена в Мои Escalations — PEARL не отправляет сообщения продавцу!",
        "navigation_hybrid_enabled_warning": "Гибридный маршрут использовал {gates} stargate и {ansiblex} соединений Ansiblex. Измените это в режиме путешествия / через шестерёнку планировщика.",
        "map_pharolux_tooltip": "Доступный Pharolux: {name}\nГибридный вариант: {jump_from} → {system} ({light_years} LY)\nЗатем {system} → {waypoint} · {gates} gate · {ansiblex} Ansiblex\nCyno использует bridge только когда пункт назначения — доступный Pharolux; иначе он заранее проходит путь через gates/Ansiblex.",
        "map_follow_force_zoom": "Масштабировать регион активного клиента",
    },
    "zh-CN": {
        "ansiblex_refresh_running": "正在更新 Ansiblex 数据…",
        "audio_filter": "WAV 音频 (*.wav)",
        "help_monitor_body": "1. PEARL 会自动尝试找到 EVE 的 Chatlogs 文件夹。\n2. 勾选一个或多个要监控的聊天频道。\n3. 为每个频道选择提示音，可使用经典、金钱、警报或你自己的 .wav 文件。\n4. 点击开始监控。\n5. 只有在开始监控之后写入的新消息才会触发提醒。\n\n首次使用时会询问是否下载公共地图数据。如果跳过，区域标签页将保持为空，直到在高级数据选项中完成下载。",
        "history_state_ready": "获取 {system}",
        "history_state_in_progress": "{system} — 进行中",
        "history_state_completed": "{system} — 已完成",
        "history_state_failed": "{system} — 失败",
        "local_record_toast": "项目已移至“我的 Escalations” — PEARL 不会向卖家发送消息！",
        "navigation_hybrid_enabled_warning": "混合路线使用了 {gates} 个星门和 {ansiblex} 条 Ansiblex 连接。可在旅行模式 / 规划器齿轮中更改此设置。",
        "map_pharolux_tooltip": "可用 Pharolux：{name}\n混合方案：{jump_from} → {system}（{light_years} LY）\n然后 {system} → {waypoint} · {gates} 个星门 · {ansiblex} 个 Ansiblex\n只有目标是可用 Pharolux 时，cyno 才会使用 bridge；否则会提前通过星门/Ansiblex 前往。",
        "map_follow_force_zoom": "缩放到当前客户端所在区域",
    },
}
for _language, _values in _PEARL_062_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_062_TRANSLATIONS["en"])
for _language, _display_name in LANGUAGE_OPTIONS:
    for _key, _value in _PEARL_062_TRANSLATIONS["en"].items():
        TRANSLATIONS[_language].setdefault(_key, _value)

_PEARL_065_TRANSLATIONS = {
    "en": {
        "build_python_warning_title": "Python build recommendation",
<<<<<<< HEAD
        "build_python_warning_body_frozen": "This version was compiled using Python {version}. Python 3.13 is the recommended build runtime for PEARL 1.1.0.",
        "build_python_warning_body_source": "This copy is running from source using Python {version}. Python 3.13 is the recommended build runtime for PEARL 1.1.0.",
=======
        "build_python_warning_body_frozen": "This version was compiled using Python {version}. Python 3.13 is the recommended build runtime for PEARL 1.0.6.",
        "build_python_warning_body_source": "This copy is running from source using Python {version}. Python 3.13 is the recommended build runtime for PEARL 1.0.6.",
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        "build_python_warning_info": "This warning concerns only people who compile PEARL from source. The official PEARL.exe already includes its Python runtime and does not require Python to be installed on the user's PC.",
        "build_python_warning_dont_show": "Don't show again",
    },
    "pt-BR": {
        "build_python_warning_title": "Recomendação da versão do Python",
<<<<<<< HEAD
        "build_python_warning_body_frozen": "Esta versão foi compilada usando Python {version}. Para o PEARL 1.1.0 é recomendado compilar usando Python 3.13.",
        "build_python_warning_body_source": "Esta cópia está sendo executada pelo source usando Python {version}. Para o PEARL 1.1.0 é recomendado usar Python 3.13.",
=======
        "build_python_warning_body_frozen": "Esta versão foi compilada usando Python {version}. Para o PEARL 1.0.6 é recomendado compilar usando Python 3.13.",
        "build_python_warning_body_source": "Esta cópia está sendo executada pelo source usando Python {version}. Para o PEARL 1.0.6 é recomendado usar Python 3.13.",
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        "build_python_warning_info": "Este aviso é somente para quem compila o PEARL pelo source. O PEARL.exe oficial já inclui o Python usado na compilação e não exige que o usuário tenha Python instalado no PC.",
        "build_python_warning_dont_show": "Não ver mais",
    },
    "es": {
        "build_python_warning_title": "Recomendación de versión de Python",
<<<<<<< HEAD
        "build_python_warning_body_frozen": "Esta versión fue compilada con Python {version}. Para PEARL 1.1.0 se recomienda usar Python 3.13.",
        "build_python_warning_body_source": "Esta copia se está ejecutando desde el código fuente con Python {version}. Para PEARL 1.1.0 se recomienda usar Python 3.13.",
=======
        "build_python_warning_body_frozen": "Esta versión fue compilada con Python {version}. Para PEARL 1.0.6 se recomienda usar Python 3.13.",
        "build_python_warning_body_source": "Esta copia se está ejecutando desde el código fuente con Python {version}. Para PEARL 1.0.6 se recomienda usar Python 3.13.",
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        "build_python_warning_info": "Este aviso solo afecta a quienes compilan PEARL desde el código fuente. El PEARL.exe oficial ya incluye su runtime de Python y no requiere Python instalado en el PC del usuario.",
        "build_python_warning_dont_show": "No volver a mostrar",
    },
    "fr": {
        "build_python_warning_title": "Recommandation de version Python",
<<<<<<< HEAD
        "build_python_warning_body_frozen": "Cette version a été compilée avec Python {version}. Python 3.13 est recommandé pour compiler PEARL 1.1.0.",
        "build_python_warning_body_source": "Cette copie est exécutée depuis les sources avec Python {version}. Python 3.13 est recommandé pour PEARL 1.1.0.",
=======
        "build_python_warning_body_frozen": "Cette version a été compilée avec Python {version}. Python 3.13 est recommandé pour compiler PEARL 1.0.6.",
        "build_python_warning_body_source": "Cette copie est exécutée depuis les sources avec Python {version}. Python 3.13 est recommandé pour PEARL 1.0.6.",
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        "build_python_warning_info": "Cet avertissement concerne uniquement les personnes qui compilent PEARL depuis les sources. Le PEARL.exe officiel inclut déjà son runtime Python et ne nécessite pas l'installation de Python sur le PC de l'utilisateur.",
        "build_python_warning_dont_show": "Ne plus afficher",
    },
    "de": {
        "build_python_warning_title": "Empfohlene Python-Version",
<<<<<<< HEAD
        "build_python_warning_body_frozen": "Diese Version wurde mit Python {version} kompiliert. Für PEARL 1.1.0 wird Python 3.13 als Build-Laufzeit empfohlen.",
        "build_python_warning_body_source": "Diese Kopie wird aus dem Quellcode mit Python {version} ausgeführt. Für PEARL 1.1.0 wird Python 3.13 empfohlen.",
=======
        "build_python_warning_body_frozen": "Diese Version wurde mit Python {version} kompiliert. Für PEARL 1.0.6 wird Python 3.13 als Build-Laufzeit empfohlen.",
        "build_python_warning_body_source": "Diese Kopie wird aus dem Quellcode mit Python {version} ausgeführt. Für PEARL 1.0.6 wird Python 3.13 empfohlen.",
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        "build_python_warning_info": "Dieser Hinweis betrifft nur Personen, die PEARL selbst aus dem Quellcode kompilieren. Die offizielle PEARL.exe enthält bereits ihre Python-Laufzeit und benötigt keine Python-Installation auf dem PC des Benutzers.",
        "build_python_warning_dont_show": "Nicht mehr anzeigen",
    },
    "it": {
        "build_python_warning_title": "Versione Python consigliata",
<<<<<<< HEAD
        "build_python_warning_body_frozen": "Questa versione è stata compilata con Python {version}. Per PEARL 1.1.0 è consigliato Python 3.13.",
        "build_python_warning_body_source": "Questa copia viene eseguita dal sorgente con Python {version}. Per PEARL 1.1.0 è consigliato Python 3.13.",
=======
        "build_python_warning_body_frozen": "Questa versione è stata compilata con Python {version}. Per PEARL 1.0.6 è consigliato Python 3.13.",
        "build_python_warning_body_source": "Questa copia viene eseguita dal sorgente con Python {version}. Per PEARL 1.0.6 è consigliato Python 3.13.",
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        "build_python_warning_info": "Questo avviso riguarda solo chi compila PEARL dal sorgente. Il PEARL.exe ufficiale include già il proprio runtime Python e non richiede Python installato sul PC dell'utente.",
        "build_python_warning_dont_show": "Non mostrare più",
    },
    "ru": {
        "build_python_warning_title": "Рекомендация по версии Python",
<<<<<<< HEAD
        "build_python_warning_body_frozen": "Эта версия собрана с Python {version}. Для сборки PEARL 1.1.0 рекомендуется Python 3.13.",
        "build_python_warning_body_source": "Эта копия запущена из исходного кода с Python {version}. Для PEARL 1.1.0 рекомендуется Python 3.13.",
=======
        "build_python_warning_body_frozen": "Эта версия собрана с Python {version}. Для сборки PEARL 1.0.6 рекомендуется Python 3.13.",
        "build_python_warning_body_source": "Эта копия запущена из исходного кода с Python {version}. Для PEARL 1.0.6 рекомендуется Python 3.13.",
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        "build_python_warning_info": "Это предупреждение относится только к тем, кто собирает PEARL из исходного кода. Официальный PEARL.exe уже содержит среду Python и не требует установленного Python на компьютере пользователя.",
        "build_python_warning_dont_show": "Больше не показывать",
    },
    "zh-CN": {
        "build_python_warning_title": "Python 版本建议",
<<<<<<< HEAD
        "build_python_warning_body_frozen": "此版本使用 Python {version} 编译。PEARL 1.1.0 建议使用 Python 3.13 进行构建。",
        "build_python_warning_body_source": "此副本正在使用 Python {version} 从源代码运行。PEARL 1.1.0 建议使用 Python 3.13。",
=======
        "build_python_warning_body_frozen": "此版本使用 Python {version} 编译。PEARL 1.0.6 建议使用 Python 3.13 进行构建。",
        "build_python_warning_body_source": "此副本正在使用 Python {version} 从源代码运行。PEARL 1.0.6 建议使用 Python 3.13。",
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
        "build_python_warning_info": "此提示仅适用于自行从源代码编译 PEARL 的用户。官方 PEARL.exe 已包含其 Python 运行时，普通用户的电脑无需安装 Python。",
        "build_python_warning_dont_show": "不再显示",
    },
}
for _language, _values in _PEARL_065_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_065_TRANSLATIONS["en"])

_PEARL_065_BATTLE_TRANSLATIONS = {
    "en": {
        "battle_blues": "Allies",
        "battle_reds": "Hostiles",
        "battle_overall_summary": "Allies: {blue_count} loss(es), {blue_isk} · Hostiles: {red_count} loss(es), {red_isk}",
        "battle_matchup": "{allies} × {hostiles}",
        "battle_report_single_side": "Battle report · {side}",
        "battle_report_label": "Battle report",
        "battle_feed_side_counts": "{blue_count} allied losses · {red_count} hostile losses",
        "battle_report_window_title": "Battle Report · {system}",
        "battle_report_heading": "Battle Report · {system} · {start}–{end} UTC",
        "battle_isk": "ISK",
    },
    "pt-BR": {
        "battle_blues": "Aliados",
        "battle_reds": "Hostis",
        "battle_overall_summary": "Aliados: {blue_count} perda(s), {blue_isk} · Hostis: {red_count} perda(s), {red_isk}",
        "battle_matchup": "{allies} × {hostiles}",
        "battle_report_single_side": "Relatório de batalha · {side}",
        "battle_report_label": "Relatório de batalha",
        "battle_feed_side_counts": "{blue_count} perdas aliadas · {red_count} perdas hostis",
        "battle_report_window_title": "Relatório de batalha · {system}",
        "battle_report_heading": "Relatório de batalha · {system} · {start}–{end} UTC",
        "battle_isk": "ISK",
    },
    "es": {
        "battle_blues": "Aliados",
        "battle_reds": "Hostiles",
        "battle_overall_summary": "Aliados: {blue_count} pérdida(s), {blue_isk} · Hostiles: {red_count} pérdida(s), {red_isk}",
        "battle_matchup": "{allies} × {hostiles}",
        "battle_report_single_side": "Informe de batalla · {side}",
        "battle_report_label": "Informe de batalla",
        "battle_feed_side_counts": "{blue_count} pérdidas aliadas · {red_count} pérdidas hostiles",
        "battle_report_window_title": "Informe de batalla · {system}",
        "battle_report_heading": "Informe de batalla · {system} · {start}–{end} UTC",
        "battle_isk": "ISK",
    },
    "fr": {
        "battle_blues": "Alliés",
        "battle_reds": "Hostiles",
        "battle_overall_summary": "Alliés : {blue_count} perte(s), {blue_isk} · Hostiles : {red_count} perte(s), {red_isk}",
        "battle_matchup": "{allies} × {hostiles}",
        "battle_report_single_side": "Rapport de bataille · {side}",
        "battle_report_label": "Rapport de bataille",
        "battle_feed_side_counts": "{blue_count} pertes alliées · {red_count} pertes hostiles",
        "battle_report_window_title": "Rapport de bataille · {system}",
        "battle_report_heading": "Rapport de bataille · {system} · {start}–{end} UTC",
        "battle_isk": "ISK",
    },
    "de": {
        "battle_blues": "Verbündete",
        "battle_reds": "Feinde",
        "battle_overall_summary": "Verbündete: {blue_count} Verlust(e), {blue_isk} · Feinde: {red_count} Verlust(e), {red_isk}",
        "battle_matchup": "{allies} × {hostiles}",
        "battle_report_single_side": "Gefechtsbericht · {side}",
        "battle_report_label": "Gefechtsbericht",
        "battle_feed_side_counts": "{blue_count} verbündete Verluste · {red_count} feindliche Verluste",
        "battle_report_window_title": "Gefechtsbericht · {system}",
        "battle_report_heading": "Gefechtsbericht · {system} · {start}–{end} UTC",
        "battle_isk": "ISK",
    },
    "it": {
        "battle_blues": "Alleati",
        "battle_reds": "Ostili",
        "battle_overall_summary": "Alleati: {blue_count} perdita(e), {blue_isk} · Ostili: {red_count} perdita(e), {red_isk}",
        "battle_matchup": "{allies} × {hostiles}",
        "battle_report_single_side": "Rapporto battaglia · {side}",
        "battle_report_label": "Rapporto battaglia",
        "battle_feed_side_counts": "{blue_count} perdite alleate · {red_count} perdite ostili",
        "battle_report_window_title": "Rapporto battaglia · {system}",
        "battle_report_heading": "Rapporto battaglia · {system} · {start}–{end} UTC",
        "battle_isk": "ISK",
    },
    "ru": {
        "battle_blues": "Союзники",
        "battle_reds": "Противники",
        "battle_overall_summary": "Союзники: {blue_count} потерь, {blue_isk} · Противники: {red_count} потерь, {red_isk}",
        "battle_matchup": "{allies} × {hostiles}",
        "battle_report_single_side": "Отчёт о бое · {side}",
        "battle_report_label": "Отчёт о бое",
        "battle_feed_side_counts": "{blue_count} потерь союзников · {red_count} потерь противника",
        "battle_report_window_title": "Отчёт о бое · {system}",
        "battle_report_heading": "Отчёт о бое · {system} · {start}–{end} UTC",
        "battle_isk": "ISK",
    },
    "zh-CN": {
        "battle_blues": "友军",
        "battle_reds": "敌军",
        "battle_overall_summary": "友军：{blue_count} 艘损失，{blue_isk} · 敌军：{red_count} 艘损失，{red_isk}",
        "battle_matchup": "{allies} × {hostiles}",
        "battle_report_single_side": "战斗报告 · {side}",
        "battle_report_label": "战斗报告",
        "battle_feed_side_counts": "友军损失 {blue_count} · 敌军损失 {red_count}",
        "battle_report_window_title": "战斗报告 · {system}",
        "battle_report_heading": "战斗报告 · {system} · {start}–{end} UTC",
        "battle_isk": "ISK",
    },
}
for _language, _values in _PEARL_065_BATTLE_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_065_BATTLE_TRANSLATIONS["en"])

_PEARL_066_TRANSLATIONS = {
    "en": {
        "map_metric_none_tooltip": "Disable the live metric overlay",
        "map_metric_npc_tooltip_button": "Ratting activity: NPC kills in the last hour",
        "map_metric_jumps_tooltip_button": "Traffic: ship jumps in the last hour. Public ESI does not expose unique pilots in space, so PEARL uses jumps as the public traffic metric.",
        "map_metric_ship_kills_tooltip_button": "Player ships destroyed in the last hour",
        "map_metric_pod_kills_tooltip_button": "Pods destroyed in the last hour",
        "map_metric_sov_tooltip_button": "Sovereignty: show systems with a published sovereignty owner",
        "map_metric_adm_tooltip_button": "ADM: Activity Defense Multiplier",
        "map_metric_skyhooks_tooltip_button": "Raidable Skyhooks: current and upcoming raid windows",
        "map_metric_scale_tooltip": "Live metric circle scale. The value is kept when you switch filters.",
        "map_live_source_tooltip": "Live map metrics use EVE's public ESI. Thera and Turnur connections use the EVE-Scout public API.",
        "map_live_updated": "Live data {time}",
        "map_live_loading": "Loading live data...",
        "map_metric_npc_tooltip": "{system}: {count} NPC kills in the last hour",
        "map_metric_jumps_tooltip": "{system}: {count} ship jumps in the last hour",
        "map_metric_ship_kills_tooltip": "{system}: {count} player ship kills in the last hour",
        "map_metric_pod_kills_tooltip": "{system}: {count} pod kills in the last hour",
        "map_metric_sov_tooltip": "{system}: sovereignty held by {owner}",
        "map_metric_adm_tooltip": "{system}: ADM {adm}\nMilitary {military} · Industry {industry} · Strategic {strategic}",
        "map_metric_skyhook_in": "raidable in {duration}",
        "map_metric_skyhook_for": "raidable for {duration}",
        "map_metric_skyhook_now": "raidable now / window not published",
        "map_metric_skyhooks_tooltip": "{system}: {count} raidable/upcoming Skyhook(s)\n{details}",
        "wormhole_time_unknown": "remaining time unknown",
        "wormhole_map_detail": "Signature {signature} · {status} · {remaining}",
        "wormhole_map_tooltip": "{hub} connection in {system}\n{details}",
        "wormhole_chat_message": "Wormhole with connection to {hub} in {system}",
        "wormhole_alert_enabled": "Alert when a Thera/Turnur connection appears in a region containing a configured ESI character",
        "wormhole_alert_sound": "Thera / Turnur sound:",
        "wormhole_alert_volume": "Thera / Turnur alert volume",
        "intel_filter_wormhole": "Thera / Turnur wormholes",
        "intel_extras_title": "Intel extras and special alerts",
    },
    "pt-BR": {
        "map_metric_none_tooltip": "Desativar a camada de métricas ao vivo",
        "map_metric_npc_tooltip_button": "Ratting: NPCs mortos na última hora",
        "map_metric_jumps_tooltip_button": "Tráfego: saltos de naves na última hora. O ESI público não fornece pilotos únicos no espaço, então o PEARL usa saltos como métrica pública de tráfego.",
        "map_metric_ship_kills_tooltip_button": "Naves de jogadores destruídas na última hora",
        "map_metric_pod_kills_tooltip_button": "Pods destruídos na última hora",
        "map_metric_sov_tooltip_button": "Soberania: mostrar sistemas com proprietário de soberania publicado",
        "map_metric_adm_tooltip_button": "ADM: multiplicador de defesa por atividade",
        "map_metric_skyhooks_tooltip_button": "Skyhooks roubáveis: janelas atuais e próximas de roubo",
        "map_metric_scale_tooltip": "Escala dos círculos da métrica ao vivo. O valor é mantido ao trocar de filtro.",
        "map_live_source_tooltip": "As métricas do mapa usam o ESI público do EVE. As conexões de Thera e Turnur usam a API pública do EVE-Scout.",
        "map_live_updated": "Dados ao vivo {time}",
        "map_live_loading": "Carregando dados ao vivo...",
        "map_metric_npc_tooltip": "{system}: {count} NPCs mortos na última hora",
        "map_metric_jumps_tooltip": "{system}: {count} saltos de naves na última hora",
        "map_metric_ship_kills_tooltip": "{system}: {count} naves de jogadores destruídas na última hora",
        "map_metric_pod_kills_tooltip": "{system}: {count} pods destruídos na última hora",
        "map_metric_sov_tooltip": "{system}: soberania de {owner}",
        "map_metric_adm_tooltip": "{system}: ADM {adm}\nMilitar {military} · Indústria {industry} · Estratégico {strategic}",
        "map_metric_skyhook_in": "roubável em {duration}",
        "map_metric_skyhook_for": "roubável por mais {duration}",
        "map_metric_skyhook_now": "roubável agora / janela não publicada",
        "map_metric_skyhooks_tooltip": "{system}: {count} Skyhook(s) roubável(is) ou próximo(s)\n{details}",
        "wormhole_time_unknown": "tempo restante desconhecido",
        "wormhole_map_detail": "Assinatura {signature} · {status} · {remaining}",
        "wormhole_map_tooltip": "Ligação com {hub} em {system}\n{details}",
        "wormhole_chat_message": "Wormhole com ligação para {hub} no local {system}",
        "wormhole_alert_enabled": "Alertar quando surgir ligação com Thera/Turnur em uma região que tenha personagem ESI configurado",
        "wormhole_alert_sound": "Som de Thera / Turnur:",
        "wormhole_alert_volume": "Volume do alerta de Thera / Turnur",
        "intel_filter_wormhole": "Wormholes Thera / Turnur",
        "intel_extras_title": "Extras de Intel e alertas especiais",
    },
    "es": {
        "map_metric_none_tooltip": "Desactivar la capa de métricas en vivo",
        "map_metric_npc_tooltip_button": "Ratting: NPC eliminados en la última hora",
        "map_metric_jumps_tooltip_button": "Tráfico: saltos de naves en la última hora. ESI público no ofrece pilotos únicos en el espacio, por eso PEARL usa los saltos como métrica pública de tráfico.",
        "map_metric_ship_kills_tooltip_button": "Naves de jugadores destruidas en la última hora",
        "map_metric_pod_kills_tooltip_button": "Pods destruidos en la última hora",
        "map_metric_sov_tooltip_button": "Soberanía: mostrar sistemas con propietario de soberanía publicado",
        "map_metric_adm_tooltip_button": "ADM: multiplicador de defensa por actividad",
        "map_metric_skyhooks_tooltip_button": "Skyhooks saqueables: ventanas actuales y próximas",
        "map_metric_scale_tooltip": "Escala de los círculos de la métrica en vivo. El valor se conserva al cambiar de filtro.",
        "map_live_source_tooltip": "Las métricas usan el ESI público de EVE. Las conexiones de Thera y Turnur usan la API pública de EVE-Scout.",
        "map_live_updated": "Datos en vivo {time}",
        "map_live_loading": "Cargando datos en vivo...",
        "map_metric_npc_tooltip": "{system}: {count} NPC eliminados en la última hora",
        "map_metric_jumps_tooltip": "{system}: {count} saltos de naves en la última hora",
        "map_metric_ship_kills_tooltip": "{system}: {count} naves de jugadores destruidas en la última hora",
        "map_metric_pod_kills_tooltip": "{system}: {count} pods destruidos en la última hora",
        "map_metric_sov_tooltip": "{system}: soberanía de {owner}",
        "map_metric_adm_tooltip": "{system}: ADM {adm}\nMilitar {military} · Industria {industry} · Estratégico {strategic}",
        "map_metric_skyhook_in": "saqueable en {duration}",
        "map_metric_skyhook_for": "saqueable durante {duration}",
        "map_metric_skyhook_now": "saqueable ahora / ventana no publicada",
        "map_metric_skyhooks_tooltip": "{system}: {count} Skyhook(s) saqueable(s) o próximo(s)\n{details}",
        "wormhole_time_unknown": "tiempo restante desconocido",
        "wormhole_map_detail": "Firma {signature} · {status} · {remaining}",
        "wormhole_map_tooltip": "Conexión con {hub} en {system}\n{details}",
        "wormhole_chat_message": "Wormhole con conexión a {hub} en {system}",
        "wormhole_alert_enabled": "Alertar cuando aparezca una conexión Thera/Turnur en una región con un personaje ESI configurado",
        "wormhole_alert_sound": "Sonido Thera / Turnur:",
        "wormhole_alert_volume": "Volumen de alerta Thera / Turnur",
        "intel_filter_wormhole": "Wormholes Thera / Turnur",
        "intel_extras_title": "Extras de Intel y alertas especiales",
    },
    "fr": {
        "map_metric_none_tooltip": "Désactiver la couche de métriques en direct",
        "map_metric_npc_tooltip_button": "Ratting : PNJ détruits durant la dernière heure",
        "map_metric_jumps_tooltip_button": "Trafic : sauts de vaisseaux durant la dernière heure. L'ESI public ne fournit pas le nombre de pilotes uniques dans l'espace, PEARL utilise donc les sauts comme métrique publique de trafic.",
        "map_metric_ship_kills_tooltip_button": "Vaisseaux de joueurs détruits durant la dernière heure",
        "map_metric_pod_kills_tooltip_button": "Pods détruits durant la dernière heure",
        "map_metric_sov_tooltip_button": "Souveraineté : afficher les systèmes avec un propriétaire publié",
        "map_metric_adm_tooltip_button": "ADM : multiplicateur de défense d'activité",
        "map_metric_skyhooks_tooltip_button": "Skyhooks pillables : fenêtres actuelles et à venir",
        "map_metric_scale_tooltip": "Échelle des cercles de métrique en direct. La valeur est conservée lors du changement de filtre.",
        "map_live_source_tooltip": "Les métriques utilisent l'ESI public d'EVE. Les connexions Thera et Turnur utilisent l'API publique EVE-Scout.",
        "map_live_updated": "Données en direct {time}",
        "map_live_loading": "Chargement des données en direct...",
        "map_metric_npc_tooltip": "{system} : {count} PNJ détruits durant la dernière heure",
        "map_metric_jumps_tooltip": "{system} : {count} sauts de vaisseaux durant la dernière heure",
        "map_metric_ship_kills_tooltip": "{system} : {count} vaisseaux de joueurs détruits durant la dernière heure",
        "map_metric_pod_kills_tooltip": "{system} : {count} pods détruits durant la dernière heure",
        "map_metric_sov_tooltip": "{system} : souveraineté détenue par {owner}",
        "map_metric_adm_tooltip": "{system} : ADM {adm}\nMilitaire {military} · Industrie {industry} · Stratégique {strategic}",
        "map_metric_skyhook_in": "pillage possible dans {duration}",
        "map_metric_skyhook_for": "pillage possible pendant {duration}",
        "map_metric_skyhook_now": "pillage possible maintenant / fenêtre non publiée",
        "map_metric_skyhooks_tooltip": "{system} : {count} Skyhook(s) pillable(s) ou à venir\n{details}",
        "wormhole_time_unknown": "temps restant inconnu",
        "wormhole_map_detail": "Signature {signature} · {status} · {remaining}",
        "wormhole_map_tooltip": "Connexion vers {hub} à {system}\n{details}",
        "wormhole_chat_message": "Wormhole avec connexion vers {hub} à {system}",
        "wormhole_alert_enabled": "Alerter lorsqu'une connexion Thera/Turnur apparaît dans une région contenant un personnage ESI configuré",
        "wormhole_alert_sound": "Son Thera / Turnur :",
        "wormhole_alert_volume": "Volume d'alerte Thera / Turnur",
        "intel_filter_wormhole": "Wormholes Thera / Turnur",
        "intel_extras_title": "Extras Intel et alertes spéciales",
    },
    "de": {
        "map_metric_none_tooltip": "Live-Metrik-Layer deaktivieren",
        "map_metric_npc_tooltip_button": "Ratting: NPC-Kills in der letzten Stunde",
        "map_metric_jumps_tooltip_button": "Verkehr: Schiffssprünge in der letzten Stunde. Das öffentliche ESI liefert keine eindeutigen Piloten im All, daher nutzt PEARL Sprünge als öffentliche Verkehrsmetrik.",
        "map_metric_ship_kills_tooltip_button": "Zerstörte Spielerschiffe in der letzten Stunde",
        "map_metric_pod_kills_tooltip_button": "Zerstörte Pods in der letzten Stunde",
        "map_metric_sov_tooltip_button": "Souveränität: Systeme mit veröffentlichtem Souveränitätsbesitzer anzeigen",
        "map_metric_adm_tooltip_button": "ADM: Activity Defense Multiplier",
        "map_metric_skyhooks_tooltip_button": "Plünderbare Skyhooks: aktuelle und kommende Fenster",
        "map_metric_scale_tooltip": "Skalierung der Live-Metrik-Kreise. Der Wert bleibt beim Filterwechsel erhalten.",
        "map_live_source_tooltip": "Live-Metriken verwenden EVEs öffentliches ESI. Thera- und Turnur-Verbindungen verwenden die öffentliche EVE-Scout-API.",
        "map_live_updated": "Live-Daten {time}",
        "map_live_loading": "Live-Daten werden geladen...",
        "map_metric_npc_tooltip": "{system}: {count} NPC-Kills in der letzten Stunde",
        "map_metric_jumps_tooltip": "{system}: {count} Schiffssprünge in der letzten Stunde",
        "map_metric_ship_kills_tooltip": "{system}: {count} zerstörte Spielerschiffe in der letzten Stunde",
        "map_metric_pod_kills_tooltip": "{system}: {count} zerstörte Pods in der letzten Stunde",
        "map_metric_sov_tooltip": "{system}: Souveränität von {owner}",
        "map_metric_adm_tooltip": "{system}: ADM {adm}\nMilitär {military} · Industrie {industry} · Strategie {strategic}",
        "map_metric_skyhook_in": "plünderbar in {duration}",
        "map_metric_skyhook_for": "noch {duration} plünderbar",
        "map_metric_skyhook_now": "jetzt plünderbar / Fenster nicht veröffentlicht",
        "map_metric_skyhooks_tooltip": "{system}: {count} plünderbare/bevorstehende Skyhook(s)\n{details}",
        "wormhole_time_unknown": "Restzeit unbekannt",
        "wormhole_map_detail": "Signatur {signature} · {status} · {remaining}",
        "wormhole_map_tooltip": "{hub}-Verbindung in {system}\n{details}",
        "wormhole_chat_message": "Wormhole mit Verbindung nach {hub} in {system}",
        "wormhole_alert_enabled": "Alarmieren, wenn eine Thera/Turnur-Verbindung in einer Region mit konfiguriertem ESI-Charakter erscheint",
        "wormhole_alert_sound": "Thera / Turnur Ton:",
        "wormhole_alert_volume": "Thera / Turnur Alarmlautstärke",
        "intel_filter_wormhole": "Thera / Turnur Wormholes",
        "intel_extras_title": "Intel-Extras und Spezialalarme",
    },
    "it": {
        "map_metric_none_tooltip": "Disattiva il livello delle metriche live",
        "map_metric_npc_tooltip_button": "Ratting: NPC distrutti nell'ultima ora",
        "map_metric_jumps_tooltip_button": "Traffico: salti di navi nell'ultima ora. L'ESI pubblico non fornisce i piloti unici nello spazio, quindi PEARL usa i salti come metrica pubblica del traffico.",
        "map_metric_ship_kills_tooltip_button": "Navi dei giocatori distrutte nell'ultima ora",
        "map_metric_pod_kills_tooltip_button": "Pod distrutti nell'ultima ora",
        "map_metric_sov_tooltip_button": "Sovranità: mostra i sistemi con proprietario pubblicato",
        "map_metric_adm_tooltip_button": "ADM: moltiplicatore di difesa dell'attività",
        "map_metric_skyhooks_tooltip_button": "Skyhook depredabili: finestre attuali e future",
        "map_metric_scale_tooltip": "Scala dei cerchi della metrica live. Il valore resta invariato quando cambi filtro.",
        "map_live_source_tooltip": "Le metriche usano l'ESI pubblico di EVE. Le connessioni Thera e Turnur usano l'API pubblica EVE-Scout.",
        "map_live_updated": "Dati live {time}",
        "map_live_loading": "Caricamento dati live...",
        "map_metric_npc_tooltip": "{system}: {count} NPC distrutti nell'ultima ora",
        "map_metric_jumps_tooltip": "{system}: {count} salti di navi nell'ultima ora",
        "map_metric_ship_kills_tooltip": "{system}: {count} navi dei giocatori distrutte nell'ultima ora",
        "map_metric_pod_kills_tooltip": "{system}: {count} pod distrutti nell'ultima ora",
        "map_metric_sov_tooltip": "{system}: sovranità di {owner}",
        "map_metric_adm_tooltip": "{system}: ADM {adm}\nMilitare {military} · Industria {industry} · Strategico {strategic}",
        "map_metric_skyhook_in": "depredabile tra {duration}",
        "map_metric_skyhook_for": "depredabile per {duration}",
        "map_metric_skyhook_now": "depredabile ora / finestra non pubblicata",
        "map_metric_skyhooks_tooltip": "{system}: {count} Skyhook depredabile/i o imminente/i\n{details}",
        "wormhole_time_unknown": "tempo rimanente sconosciuto",
        "wormhole_map_detail": "Firma {signature} · {status} · {remaining}",
        "wormhole_map_tooltip": "Connessione con {hub} in {system}\n{details}",
        "wormhole_chat_message": "Wormhole con collegamento a {hub} in {system}",
        "wormhole_alert_enabled": "Avvisa quando appare una connessione Thera/Turnur in una regione con un personaggio ESI configurato",
        "wormhole_alert_sound": "Suono Thera / Turnur:",
        "wormhole_alert_volume": "Volume avviso Thera / Turnur",
        "intel_filter_wormhole": "Wormhole Thera / Turnur",
        "intel_extras_title": "Extra Intel e avvisi speciali",
    },
    "ru": {
        "map_metric_none_tooltip": "Отключить слой онлайн-метрик",
        "map_metric_npc_tooltip_button": "Раттинг: убийства NPC за последний час",
        "map_metric_jumps_tooltip_button": "Трафик: прыжки кораблей за последний час. Публичный ESI не показывает уникальных пилотов в космосе, поэтому PEARL использует прыжки как публичную метрику трафика.",
        "map_metric_ship_kills_tooltip_button": "Уничтоженные корабли игроков за последний час",
        "map_metric_pod_kills_tooltip_button": "Уничтоженные капсулы за последний час",
        "map_metric_sov_tooltip_button": "Суверенитет: системы с опубликованным владельцем",
        "map_metric_adm_tooltip_button": "ADM: множитель защиты активности",
        "map_metric_skyhooks_tooltip_button": "Доступные для рейда Skyhook: текущие и будущие окна",
        "map_metric_scale_tooltip": "Масштаб кругов онлайн-метрики. Значение сохраняется при смене фильтра.",
        "map_live_source_tooltip": "Онлайн-метрики используют публичный ESI EVE. Соединения Thera и Turnur используют публичный API EVE-Scout.",
        "map_live_updated": "Онлайн-данные {time}",
        "map_live_loading": "Загрузка онлайн-данных...",
        "map_metric_npc_tooltip": "{system}: {count} убийств NPC за последний час",
        "map_metric_jumps_tooltip": "{system}: {count} прыжков кораблей за последний час",
        "map_metric_ship_kills_tooltip": "{system}: {count} уничтоженных кораблей игроков за последний час",
        "map_metric_pod_kills_tooltip": "{system}: {count} уничтоженных капсул за последний час",
        "map_metric_sov_tooltip": "{system}: суверенитет {owner}",
        "map_metric_adm_tooltip": "{system}: ADM {adm}\nВоенный {military} · Промышленный {industry} · Стратегический {strategic}",
        "map_metric_skyhook_in": "доступен для рейда через {duration}",
        "map_metric_skyhook_for": "доступен для рейда ещё {duration}",
        "map_metric_skyhook_now": "доступен для рейда сейчас / окно не опубликовано",
        "map_metric_skyhooks_tooltip": "{system}: {count} текущих/будущих Skyhook для рейда\n{details}",
        "wormhole_time_unknown": "оставшееся время неизвестно",
        "wormhole_map_detail": "Сигнатура {signature} · {status} · {remaining}",
        "wormhole_map_tooltip": "Соединение с {hub} в {system}\n{details}",
        "wormhole_chat_message": "Wormhole с соединением в {hub} в системе {system}",
        "wormhole_alert_enabled": "Оповещать о соединении Thera/Turnur в регионе с настроенным ESI-персонажем",
        "wormhole_alert_sound": "Звук Thera / Turnur:",
        "wormhole_alert_volume": "Громкость оповещения Thera / Turnur",
        "intel_filter_wormhole": "Wormhole Thera / Turnur",
        "intel_extras_title": "Дополнительный Intel и специальные оповещения",
    },
    "zh-CN": {
        "map_metric_none_tooltip": "关闭实时指标图层",
        "map_metric_npc_tooltip_button": "刷怪活动：过去一小时 NPC 击杀数",
        "map_metric_jumps_tooltip_button": "交通：过去一小时舰船跳跃数。公共 ESI 不提供太空中的唯一玩家数量，因此 PEARL 使用跳跃数作为公共交通指标。",
        "map_metric_ship_kills_tooltip_button": "过去一小时玩家舰船损失数",
        "map_metric_pod_kills_tooltip_button": "过去一小时逃生舱损失数",
        "map_metric_sov_tooltip_button": "主权：显示已发布主权拥有者的星系",
        "map_metric_adm_tooltip_button": "ADM：活动防御倍数",
        "map_metric_skyhooks_tooltip_button": "可掠夺 Skyhook：当前和即将到来的窗口",
        "map_metric_scale_tooltip": "实时指标圆圈缩放。切换筛选器时会保留该数值。",
        "map_live_source_tooltip": "实时地图指标使用 EVE 公共 ESI。Thera 和 Turnur 连接使用 EVE-Scout 公共 API。",
        "map_live_updated": "实时数据 {time}",
        "map_live_loading": "正在加载实时数据...",
        "map_metric_npc_tooltip": "{system}：过去一小时 {count} 个 NPC 击杀",
        "map_metric_jumps_tooltip": "{system}：过去一小时 {count} 次舰船跳跃",
        "map_metric_ship_kills_tooltip": "{system}：过去一小时 {count} 艘玩家舰船被毁",
        "map_metric_pod_kills_tooltip": "{system}：过去一小时 {count} 个逃生舱被毁",
        "map_metric_sov_tooltip": "{system}：主权属于 {owner}",
        "map_metric_adm_tooltip": "{system}：ADM {adm}\n军事 {military} · 工业 {industry} · 战略 {strategic}",
        "map_metric_skyhook_in": "{duration} 后可掠夺",
        "map_metric_skyhook_for": "还可掠夺 {duration}",
        "map_metric_skyhook_now": "当前可掠夺 / 未发布窗口",
        "map_metric_skyhooks_tooltip": "{system}：{count} 个当前/即将可掠夺的 Skyhook\n{details}",
        "wormhole_time_unknown": "剩余时间未知",
        "wormhole_map_detail": "信号 {signature} · {status} · {remaining}",
        "wormhole_map_tooltip": "{system} 的 {hub} 连接\n{details}",
        "wormhole_chat_message": "{system} 出现连接到 {hub} 的虫洞",
        "wormhole_alert_enabled": "当含有已配置 ESI 角色的区域出现 Thera/Turnur 连接时提醒",
        "wormhole_alert_sound": "Thera / Turnur 声音：",
        "wormhole_alert_volume": "Thera / Turnur 提醒音量",
        "intel_filter_wormhole": "Thera / Turnur 虫洞",
        "intel_extras_title": "Intel 扩展与特殊提醒",
    },
}
for _language, _values in _PEARL_066_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_066_TRANSLATIONS["en"])

_PEARL_067_EN = {
    "map_universe_tooltip": "Universe view: show all regions",
    "map_layer_sovereignty": "Sovereignty",
    "map_cal_adm_font": "ADM text size",
    "map_cal_adm_offset_x": "ADM text X offset",
    "map_cal_adm_offset_y": "ADM text Y offset",
    "wormhole_universe_tooltip": "{region}: {hub} connection\nSystems: {systems}",
    "map_favorites_button": "Favorites ⭐",
    "map_favorites_tooltip": "Open favorite and saved locations",
    "navigation_favorites_dialog_title": "Favorite locations",
    "navigation_use_thera_turnur": "Use Thera / Turnur shortcuts",
    "navigation_use_thera_turnur_tooltip": "Optionally use currently known Thera and Turnur wormhole exits for A > B gate routes.",
    "route_step_wormhole": "WORMHOLE",
    "navigation_wormhole_route_manual": "This route crosses Thera or Turnur. Follow the wormhole crossing manually; ESI cannot send a wormhole as a waypoint.",
}

_PEARL_067_PT = {
    "map_universe_tooltip": "Visão do Universo: mostrar todas as regiões",
    "map_layer_sovereignty": "Soberania",
    "map_cal_adm_font": "Tamanho do texto ADM",
    "map_cal_adm_offset_x": "Ajuste X do texto ADM",
    "map_cal_adm_offset_y": "Ajuste Y do texto ADM",
    "wormhole_universe_tooltip": "{region}: ligação {hub}\nSistemas: {systems}",
    "map_favorites_button": "Favoritas ⭐",
    "map_favorites_tooltip": "Abrir locais favoritos e salvos",
    "navigation_favorites_dialog_title": "Locais favoritos",
    "navigation_use_thera_turnur": "Usar atalhos Thera / Turnur",
    "navigation_use_thera_turnur_tooltip": "Permite usar as saídas conhecidas de Thera e Turnur como atalhos opcionais nas rotas A > B por gates.",
    "route_step_wormhole": "WORMHOLE",
    "navigation_wormhole_route_manual": "Esta rota atravessa Thera ou Turnur. Faça a travessia do wormhole manualmente, o ESI não consegue enviar um wormhole como waypoint.",
}

_PEARL_067_TRANSLATIONS = {
    "en": dict(_PEARL_067_EN),
    "pt-BR": dict(_PEARL_067_PT),
    "es": dict(_PEARL_067_EN),
    "fr": dict(_PEARL_067_EN),
    "de": dict(_PEARL_067_EN),
    "it": dict(_PEARL_067_EN),
    "ru": dict(_PEARL_067_EN),
    "zh-CN": dict(_PEARL_067_EN),
}
for _language, _values in _PEARL_067_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_067_TRANSLATIONS["en"])

_PEARL_070_TRANSLATIONS = {
    "en": {
        "tab_pathfinder": "Pathfinder",
        "pathfinder_login_notice": "This tab integrates the hosted Pathfinder web app with PEARL's map. Pathfinder requires its own ESI login, separate from PEARL ESI. PEARL does not share your Pathfinder password or tokens. Sign in inside this tab once; the Windows web component keeps the Pathfinder web session when the site permits it.",
        "pathfinder_status_login_required": 'Pathfinder: separate ESI login required',
        "pathfinder_back": "← Back",
        "pathfinder_forward": "Forward →",
        "pathfinder_reload": "Reload",
        "pathfinder_home": "Pathfinder",
        "pathfinder_open_external": "Open in browser",
        "pathfinder_integrate": "Integrate wormholes with PEARL map",
        "pathfinder_auto_detached": "Show Pathfinder in detached map while in W-space",
        "pathfinder_status_loading": "Pathfinder: loading...",
        "pathfinder_status_ready": "Pathfinder: connected",
        "pathfinder_status_unavailable": "Pathfinder: unavailable",
        "pathfinder_webview_missing": 'The native Windows web component (WebView2) is unavailable. Run install_requirements.bat and make sure Microsoft Edge WebView2 Runtime is installed. Pathfinder can still be opened in your external browser.',
        "pathfinder_map_tooltip": "Pathfinder wormhole in {system}\nLeads to: {destinations}\nMap: {maps}",
        "pathfinder_map_label": "WH → {destination}",
        "pathfinder_map_label_multiple": "WH ×{count}",
        "pathfinder_universe_tooltip": "{region}: Pathfinder wormhole connections\nSystems: {systems}",
    },
    "pt-BR": {
        "tab_pathfinder": "Pathfinder",
        "pathfinder_login_notice": 'Esta aba integra o aplicativo web hospedado do Pathfinder ao mapa do PEARL. O Pathfinder exige login ESI próprio, separado do ESI do PEARL. O PEARL não compartilha senha nem tokens do Pathfinder. Faça o login dentro desta aba uma vez; o componente web do Windows mantém a sessão do Pathfinder quando o site permite.',
        "pathfinder_status_login_required": 'Pathfinder: login ESI separado necessário',
        "pathfinder_back": "← Voltar",
        "pathfinder_forward": "Avançar →",
        "pathfinder_reload": "Recarregar",
        "pathfinder_home": "Pathfinder",
        "pathfinder_open_external": "Abrir no navegador",
        "pathfinder_integrate": "Integrar wormholes ao mapa do PEARL",
        "pathfinder_auto_detached": "Mostrar Pathfinder no mapa destacado dentro de W-space",
        "pathfinder_status_loading": "Pathfinder: carregando...",
        "pathfinder_status_ready": "Pathfinder: conectado",
        "pathfinder_status_unavailable": "Pathfinder: indisponível",
        "pathfinder_webview_missing": 'O componente web nativo do Windows (WebView2) está indisponível. Execute install_requirements.bat e verifique se o Microsoft Edge WebView2 Runtime está instalado. O Pathfinder ainda pode ser aberto no navegador externo.',
        "pathfinder_map_tooltip": "Wormhole do Pathfinder em {system}\nLeva para: {destinations}\nMapa: {maps}",
        "pathfinder_map_label": "WH → {destination}",
        "pathfinder_map_label_multiple": "WH ×{count}",
        "pathfinder_universe_tooltip": "{region}: conexões de wormhole do Pathfinder\nSistemas: {systems}",
    },
    "es": {
        "tab_pathfinder": "Pathfinder",
        "pathfinder_login_notice": 'Esta pestaña integra la aplicación web alojada de Pathfinder con el mapa de PEARL. Pathfinder requiere su propio inicio de sesión ESI, separado del ESI de PEARL. PEARL no comparte contraseñas ni tokens de Pathfinder. Inicia sesión una vez dentro de esta pestaña; el componente web de Windows mantiene la sesión cuando el sitio lo permite.',
        "pathfinder_status_login_required": 'Pathfinder: se requiere inicio ESI separado',
        "pathfinder_back": "← Atrás",
        "pathfinder_forward": "Adelante →",
        "pathfinder_reload": "Recargar",
        "pathfinder_home": "Pathfinder",
        "pathfinder_open_external": "Abrir en navegador",
        "pathfinder_integrate": "Integrar wormholes con el mapa de PEARL",
        "pathfinder_auto_detached": "Mostrar Pathfinder en el mapa separado dentro de W-space",
        "pathfinder_status_loading": "Pathfinder: cargando...",
        "pathfinder_status_ready": "Pathfinder: conectado",
        "pathfinder_status_unavailable": "Pathfinder: no disponible",
        "pathfinder_webview_missing": 'El componente web nativo de Windows (WebView2) no está disponible. Ejecuta install_requirements.bat y comprueba que Microsoft Edge WebView2 Runtime esté instalado. Pathfinder aún puede abrirse en el navegador externo.',
        "pathfinder_map_tooltip": "Wormhole de Pathfinder en {system}\nLleva a: {destinations}\nMapa: {maps}",
        "pathfinder_map_label": "WH → {destination}",
        "pathfinder_map_label_multiple": "WH ×{count}",
        "pathfinder_universe_tooltip": "{region}: conexiones wormhole de Pathfinder\nSistemas: {systems}",
    },
    "fr": {
        "tab_pathfinder": "Pathfinder",
        "pathfinder_login_notice": "Cet onglet intègre l'application web Pathfinder hébergée à la carte de PEARL. Pathfinder nécessite sa propre connexion ESI, distincte de l'ESI de PEARL. PEARL ne partage ni mot de passe ni jetons Pathfinder. Connectez-vous une fois dans cet onglet ; le composant web Windows conserve la session lorsque le site le permet.",
        "pathfinder_status_login_required": 'Pathfinder : connexion ESI séparée requise',
        "pathfinder_back": "← Retour",
        "pathfinder_forward": "Suivant →",
        "pathfinder_reload": "Recharger",
        "pathfinder_home": "Pathfinder",
        "pathfinder_open_external": "Ouvrir dans le navigateur",
        "pathfinder_integrate": "Intégrer les wormholes à la carte PEARL",
        "pathfinder_auto_detached": "Afficher Pathfinder dans la carte détachée en W-space",
        "pathfinder_status_loading": "Pathfinder : chargement...",
        "pathfinder_status_ready": "Pathfinder : connecté",
        "pathfinder_status_unavailable": "Pathfinder : indisponible",
        "pathfinder_webview_missing": 'Le composant web natif de Windows (WebView2) est indisponible. Exécutez install_requirements.bat et vérifiez que Microsoft Edge WebView2 Runtime est installé. Pathfinder peut toujours être ouvert dans le navigateur externe.',
        "pathfinder_map_tooltip": "Wormhole Pathfinder dans {system}\nMène vers : {destinations}\nCarte : {maps}",
        "pathfinder_map_label": "WH → {destination}",
        "pathfinder_map_label_multiple": "WH ×{count}",
        "pathfinder_universe_tooltip": "{region} : connexions wormhole Pathfinder\nSystèmes : {systems}",
    },
    "de": {
        "tab_pathfinder": "Pathfinder",
        "pathfinder_login_notice": 'Dieser Tab integriert die gehostete Pathfinder-Webanwendung in die PEARL-Karte. Pathfinder benötigt einen eigenen ESI-Login, getrennt vom PEARL-ESI. PEARL teilt keine Pathfinder-Passwörter oder Tokens. Melde dich einmal in diesem Tab an; die Windows-Webkomponente behält die Sitzung bei, wenn die Website dies zulässt.',
        "pathfinder_status_login_required": 'Pathfinder: separater ESI-Login erforderlich',
        "pathfinder_back": "← Zurück",
        "pathfinder_forward": "Vor →",
        "pathfinder_reload": "Neu laden",
        "pathfinder_home": "Pathfinder",
        "pathfinder_open_external": "Im Browser öffnen",
        "pathfinder_integrate": "Wormholes in die PEARL-Karte integrieren",
        "pathfinder_auto_detached": "Pathfinder im abgetrennten Kartenfenster in W-Space anzeigen",
        "pathfinder_status_loading": "Pathfinder: lädt...",
        "pathfinder_status_ready": "Pathfinder: verbunden",
        "pathfinder_status_unavailable": "Pathfinder: nicht verfügbar",
        "pathfinder_webview_missing": 'Die native Windows-Webkomponente (WebView2) ist nicht verfügbar. Führe install_requirements.bat aus und prüfe, ob Microsoft Edge WebView2 Runtime installiert ist. Pathfinder kann weiterhin im externen Browser geöffnet werden.',
        "pathfinder_map_tooltip": "Pathfinder-Wormhole in {system}\nFührt nach: {destinations}\nKarte: {maps}",
        "pathfinder_map_label": "WH → {destination}",
        "pathfinder_map_label_multiple": "WH ×{count}",
        "pathfinder_universe_tooltip": "{region}: Pathfinder-Wormhole-Verbindungen\nSysteme: {systems}",
    },
    "it": {
        "tab_pathfinder": "Pathfinder",
        "pathfinder_login_notice": "Questa scheda integra l'app web Pathfinder ospitata con la mappa di PEARL. Pathfinder richiede un proprio accesso ESI, separato dall'ESI di PEARL. PEARL non condivide password o token di Pathfinder. Accedi una volta in questa scheda; il componente web di Windows mantiene la sessione quando il sito lo consente.",
        "pathfinder_status_login_required": 'Pathfinder: accesso ESI separato richiesto',
        "pathfinder_back": "← Indietro",
        "pathfinder_forward": "Avanti →",
        "pathfinder_reload": "Ricarica",
        "pathfinder_home": "Pathfinder",
        "pathfinder_open_external": "Apri nel browser",
        "pathfinder_integrate": "Integra i wormhole nella mappa PEARL",
        "pathfinder_auto_detached": "Mostra Pathfinder nella mappa separata in W-space",
        "pathfinder_status_loading": "Pathfinder: caricamento...",
        "pathfinder_status_ready": "Pathfinder: connesso",
        "pathfinder_status_unavailable": "Pathfinder: non disponibile",
        "pathfinder_webview_missing": 'Il componente web nativo di Windows (WebView2) non è disponibile. Esegui install_requirements.bat e verifica che Microsoft Edge WebView2 Runtime sia installato. Pathfinder può comunque essere aperto nel browser esterno.',
        "pathfinder_map_tooltip": "Wormhole Pathfinder in {system}\nPorta a: {destinations}\nMappa: {maps}",
        "pathfinder_map_label": "WH → {destination}",
        "pathfinder_map_label_multiple": "WH ×{count}",
        "pathfinder_universe_tooltip": "{region}: connessioni wormhole Pathfinder\nSistemi: {systems}",
    },
    "ru": {
        "tab_pathfinder": "Pathfinder",
        "pathfinder_login_notice": 'Эта вкладка интегрирует размещённое веб-приложение Pathfinder с картой PEARL. Pathfinder требует отдельный вход ESI, не связанный с ESI PEARL. PEARL не передаёт пароли или токены Pathfinder. Войдите один раз в этой вкладке; веб-компонент Windows сохраняет сессию, когда сайт это допускает.',
        "pathfinder_status_login_required": 'Pathfinder: требуется отдельный вход ESI',
        "pathfinder_back": "← Назад",
        "pathfinder_forward": "Вперёд →",
        "pathfinder_reload": "Обновить",
        "pathfinder_home": "Pathfinder",
        "pathfinder_open_external": "Открыть в браузере",
        "pathfinder_integrate": "Интегрировать wormhole с картой PEARL",
        "pathfinder_auto_detached": "Показывать Pathfinder в отдельной карте в W-space",
        "pathfinder_status_loading": "Pathfinder: загрузка...",
        "pathfinder_status_ready": "Pathfinder: подключён",
        "pathfinder_status_unavailable": "Pathfinder: недоступен",
        "pathfinder_webview_missing": 'Нативный веб-компонент Windows (WebView2) недоступен. Запустите install_requirements.bat и убедитесь, что установлен Microsoft Edge WebView2 Runtime. Pathfinder всё ещё можно открыть во внешнем браузере.',
        "pathfinder_map_tooltip": "Wormhole Pathfinder в {system}\nВедёт в: {destinations}\nКарта: {maps}",
        "pathfinder_map_label": "WH → {destination}",
        "pathfinder_map_label_multiple": "WH ×{count}",
        "pathfinder_universe_tooltip": "{region}: wormhole-соединения Pathfinder\nСистемы: {systems}",
    },
    "zh-CN": {
        "tab_pathfinder": "Pathfinder",
        "pathfinder_login_notice": '此标签页把托管的 Pathfinder Web 应用与 PEARL 地图集成。Pathfinder 需要独立的 ESI 登录，与 PEARL 的 ESI 登录分开。PEARL 不会共享 Pathfinder 密码或令牌。请在此标签页中登录一次；在站点允许的情况下，Windows Web 组件会保留 Pathfinder 会话。',
        "pathfinder_status_login_required": 'Pathfinder：需要单独的 ESI 登录',
        "pathfinder_back": "← 后退",
        "pathfinder_forward": "前进 →",
        "pathfinder_reload": "刷新",
        "pathfinder_home": "Pathfinder",
        "pathfinder_open_external": "在浏览器中打开",
        "pathfinder_integrate": "将虫洞整合到 PEARL 地图",
        "pathfinder_auto_detached": "进入虫洞空间时在独立地图中显示 Pathfinder",
        "pathfinder_status_loading": "Pathfinder：加载中...",
        "pathfinder_status_ready": "Pathfinder：已连接",
        "pathfinder_status_unavailable": "Pathfinder：不可用",
        "pathfinder_webview_missing": 'Windows 原生 Web 组件（WebView2）不可用。请运行 install_requirements.bat，并确认已安装 Microsoft Edge WebView2 Runtime。仍可在外部浏览器中打开 Pathfinder。',
        "pathfinder_map_tooltip": "{system} 的 Pathfinder 虫洞\n通往：{destinations}\n地图：{maps}",
        "pathfinder_map_label": "WH → {destination}",
        "pathfinder_map_label_multiple": "WH ×{count}",
        "pathfinder_universe_tooltip": "{region}：Pathfinder 虫洞连接\n星系：{systems}",
    },
}
for _language, _values in _PEARL_070_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_070_TRANSLATIONS["en"])

_PEARL_072_TRANSLATIONS = {
    "en": {
        "navigation_use_ansiblex_gates_tooltip": "Allow A > B gate routes to use available Ansiblex jump gates.",
        "navigation_use_pathfinder_wormholes": "Use wormhole / Pathfinder routes",
        "navigation_use_pathfinder_wormholes_tooltip": "Allow gate routes to use wormhole connections currently known by the integrated Pathfinder map. Routes containing a wormhole cannot be sent completely through ESI.",
        "navigation_keep_routes_on_close": "keep routes on close",
        "navigation_keep_routes_on_close_tooltip": "Keep calculated route lines and route state between PEARL sessions. Disabled by default; route inputs and settings still remain saved.",
        "wormhole_alert_volume_uses_danger": "Thera/Turnur alert volume uses the Intel & Danger volume in PEARL settings.",
        "lite_mode_label": "Lite Mode",
        "lite_mode_title": "PEARL Lite Mode",
        "lite_mode_warning": "This will disable animations and reduce CPU usage at the cost of responsiveness. Intended for less powerful computers - it may disable visual PEARL features.",
        "lite_mode_restart_notice": "Lite Mode was disabled. PEARL will restart briefly to restore animations, timers and visual components cleanly.",
        "navigation_highsec_capital_title": "Capital route blocked",
        "navigation_highsec_capital_blocked": "Highsec gates cannot carry that much firepower, capital ships cannot enter highsec!",
    },
    "pt-BR": {
        "navigation_use_ansiblex_gates_tooltip": "Permite que as rotas A > B por gates usem jump gates Ansiblex disponíveis.",
        "navigation_use_pathfinder_wormholes": "Usar rotas de wormhole / Pathfinder",
        "navigation_use_pathfinder_wormholes_tooltip": "Permite que rotas por gates usem conexões de wormhole conhecidas pelo mapa integrado do Pathfinder. Rotas com wormhole não podem ser enviadas completamente pelo ESI.",
        "navigation_keep_routes_on_close": "manter rotas ao fechar",
        "navigation_keep_routes_on_close_tooltip": "Mantém linhas e estado das rotas calculadas entre sessões do PEARL. Desligado por padrão; campos e configurações de rota continuam salvos.",
        "wormhole_alert_volume_uses_danger": "O volume dos alertas de Thera/Turnur usa o mesmo volume de Intel & Danger nas configurações do PEARL.",
        "lite_mode_label": "Modo Lite",
        "lite_mode_title": "Modo Lite do PEARL",
        "lite_mode_warning": "Isto desligará animações, reduzirá o consumo da CPU ao custo de desempenho. Dedicado aos computadores menos potentes - pode desabilitar funções visuais do PEARL.",
        "lite_mode_restart_notice": "O Modo Lite foi desligado. O PEARL será reiniciado brevemente para restaurar animações, timers e componentes visuais corretamente.",
        "navigation_highsec_capital_title": "Rota de capital bloqueada",
        "navigation_highsec_capital_blocked": "Os gates de highsec não vão conseguir transportar tanto poder de fogo, capitais não entram em highsec!",
    },
    "es": {
        "navigation_use_ansiblex_gates_tooltip": "Permite que las rutas A > B por gates usen jump gates Ansiblex disponibles.",
        "navigation_use_pathfinder_wormholes": "Usar rutas de wormhole / Pathfinder",
        "navigation_use_pathfinder_wormholes_tooltip": "Permite usar conexiones de wormhole conocidas por el mapa integrado de Pathfinder. Las rutas con wormhole no pueden enviarse completamente por ESI.",
        "navigation_keep_routes_on_close": "mantener rutas al cerrar",
        "navigation_keep_routes_on_close_tooltip": "Conserva las líneas y el estado de las rutas calculadas entre sesiones. Desactivado por defecto.",
        "wormhole_alert_volume_uses_danger": "El volumen de alertas Thera/Turnur usa el volumen Intel & Danger de la configuración de PEARL.",
        "lite_mode_label": "Modo Lite",
        "lite_mode_title": "Modo Lite de PEARL",
        "lite_mode_warning": "Esto desactiva animaciones y reduce el uso de CPU a costa de respuesta. Pensado para equipos menos potentes; puede desactivar funciones visuales de PEARL.",
        "lite_mode_restart_notice": "Modo Lite desactivado. PEARL se reiniciará brevemente para restaurar animaciones y componentes visuales.",
        "navigation_highsec_capital_title": "Ruta de capital bloqueada",
        "navigation_highsec_capital_blocked": "¡Los gates de highsec no pueden transportar tanto poder de fuego; las naves capitales no entran en highsec!",
    },
    "fr": {
        "navigation_use_ansiblex_gates_tooltip": "Autorise les routes A > B à utiliser les jump gates Ansiblex disponibles.",
        "navigation_use_pathfinder_wormholes": "Utiliser les routes wormhole / Pathfinder",
        "navigation_use_pathfinder_wormholes_tooltip": "Autorise les connexions wormhole connues par Pathfinder. Une route avec wormhole ne peut pas être envoyée entièrement via ESI.",
        "navigation_keep_routes_on_close": "garder les routes à la fermeture",
        "navigation_keep_routes_on_close_tooltip": "Conserve les lignes et l'état des routes calculées entre les sessions. Désactivé par défaut.",
        "wormhole_alert_volume_uses_danger": "Le volume des alertes Thera/Turnur utilise le volume Intel & Danger des paramètres PEARL.",
        "lite_mode_label": "Mode Lite",
        "lite_mode_title": "Mode Lite de PEARL",
        "lite_mode_warning": "Désactive les animations et réduit l'utilisation CPU au prix de la réactivité. Destiné aux PC moins puissants; certaines fonctions visuelles peuvent être désactivées.",
        "lite_mode_restart_notice": "Le Mode Lite est désactivé. PEARL va redémarrer brièvement pour restaurer proprement les animations et composants visuels.",
        "navigation_highsec_capital_title": "Route de capital bloquée",
        "navigation_highsec_capital_blocked": "Les gates highsec ne peuvent pas transporter autant de puissance de feu, les vaisseaux capitaux n'entrent pas en highsec !",
    },
    "de": {
        "navigation_use_ansiblex_gates_tooltip": "A > B Gate-Routen dürfen verfügbare Ansiblex Jump Gates verwenden.",
        "navigation_use_pathfinder_wormholes": "Wormhole-/Pathfinder-Routen verwenden",
        "navigation_use_pathfinder_wormholes_tooltip": "Erlaubt Wormhole-Verbindungen aus der integrierten Pathfinder-Karte. Wormhole-Routen können nicht vollständig über ESI gesendet werden.",
        "navigation_keep_routes_on_close": "Routen beim Schließen behalten",
        "navigation_keep_routes_on_close_tooltip": "Behält berechnete Routenlinien und -zustände zwischen Sitzungen. Standardmäßig deaktiviert.",
        "wormhole_alert_volume_uses_danger": "Thera/Turnur-Alarme verwenden die Intel-&-Danger-Lautstärke in den PEARL-Einstellungen.",
        "lite_mode_label": "Lite-Modus",
        "lite_mode_title": "PEARL Lite-Modus",
        "lite_mode_warning": "Deaktiviert Animationen und senkt die CPU-Last auf Kosten der Reaktionsgeschwindigkeit. Für schwächere PCs; visuelle PEARL-Funktionen können deaktiviert werden.",
        "lite_mode_restart_notice": "Lite-Modus deaktiviert. PEARL wird kurz neu gestartet, um Animationen und visuelle Komponenten sauber wiederherzustellen.",
        "navigation_highsec_capital_title": "Capital-Route blockiert",
        "navigation_highsec_capital_blocked": "Highsec-Gates können so viel Feuerkraft nicht transportieren; Capital-Schiffe können Highsec nicht betreten!",
    },
    "it": {
        "navigation_use_ansiblex_gates_tooltip": "Consente alle rotte A > B di usare i jump gate Ansiblex disponibili.",
        "navigation_use_pathfinder_wormholes": "Usa rotte wormhole / Pathfinder",
        "navigation_use_pathfinder_wormholes_tooltip": "Consente l'uso delle connessioni wormhole note alla mappa Pathfinder integrata. Le rotte wormhole non possono essere inviate interamente via ESI.",
        "navigation_keep_routes_on_close": "mantieni rotte alla chiusura",
        "navigation_keep_routes_on_close_tooltip": "Mantiene linee e stato delle rotte calcolate tra le sessioni. Disattivato per impostazione predefinita.",
        "wormhole_alert_volume_uses_danger": "Il volume degli avvisi Thera/Turnur usa il volume Intel & Danger nelle impostazioni PEARL.",
        "lite_mode_label": "Modalità Lite",
        "lite_mode_title": "Modalità Lite PEARL",
        "lite_mode_warning": "Disattiva le animazioni e riduce l'uso CPU a costo della reattività. Pensata per PC meno potenti; può disattivare funzioni visive di PEARL.",
        "lite_mode_restart_notice": "Modalità Lite disattivata. PEARL verrà riavviato brevemente per ripristinare correttamente animazioni e componenti visivi.",
        "navigation_highsec_capital_title": "Rotta capital bloccata",
        "navigation_highsec_capital_blocked": "I gate highsec non possono trasportare tanta potenza di fuoco; le navi capital non possono entrare in highsec!",
    },
    "ru": {
        "navigation_use_ansiblex_gates_tooltip": "Разрешает маршрутам A > B использовать доступные Ansiblex jump gate.",
        "navigation_use_pathfinder_wormholes": "Использовать маршруты wormhole / Pathfinder",
        "navigation_use_pathfinder_wormholes_tooltip": "Разрешает использовать wormhole-соединения из интегрированной карты Pathfinder. Маршрут с wormhole нельзя полностью отправить через ESI.",
        "navigation_keep_routes_on_close": "сохранять маршруты при закрытии",
        "navigation_keep_routes_on_close_tooltip": "Сохраняет линии и состояние рассчитанных маршрутов между запусками. По умолчанию выключено.",
        "wormhole_alert_volume_uses_danger": "Громкость предупреждений Thera/Turnur использует громкость Intel & Danger в настройках PEARL.",
        "lite_mode_label": "Lite Mode",
        "lite_mode_title": "PEARL Lite Mode",
        "lite_mode_warning": "Отключает анимации и снижает нагрузку CPU ценой отзывчивости. Для менее мощных компьютеров; некоторые визуальные функции PEARL могут быть отключены.",
        "lite_mode_restart_notice": "Lite Mode отключён. PEARL кратко перезапустится, чтобы корректно восстановить анимации и визуальные компоненты.",
        "navigation_highsec_capital_title": "Маршрут capital заблокирован",
        "navigation_highsec_capital_blocked": "Highsec-гейты не могут пропустить такую огневую мощь; capital-корабли не входят в highsec!",
    },
    "zh-CN": {
        "navigation_use_ansiblex_gates_tooltip": "允许 A > B 星门路线使用可用的 Ansiblex 跳跃门。",
        "navigation_use_pathfinder_wormholes": "使用虫洞 / Pathfinder 路线",
        "navigation_use_pathfinder_wormholes_tooltip": "允许路线使用 Pathfinder 集成地图中已知的虫洞连接。包含虫洞的路线无法通过 ESI 完整发送。",
        "navigation_keep_routes_on_close": "关闭时保留路线",
        "navigation_keep_routes_on_close_tooltip": "在 PEARL 会话之间保留已计算的路线和线路。默认关闭。",
        "wormhole_alert_volume_uses_danger": "Thera/Turnur 警报使用 PEARL 设置中的 Intel & Danger 音量。",
        "lite_mode_label": "轻量模式",
        "lite_mode_title": "PEARL 轻量模式",
        "lite_mode_warning": "这会关闭动画并降低 CPU 使用率，但会牺牲响应速度。面向性能较低的电脑，可能会禁用部分 PEARL 视觉功能。",
        "lite_mode_restart_notice": "轻量模式已关闭。PEARL 将短暂重启，以正确恢复动画、定时器和视觉组件。",
        "navigation_highsec_capital_title": "旗舰路线已阻止",
        "navigation_highsec_capital_blocked": "高安星门无法承载这么强的火力，旗舰不能进入高安！",
    },
}
for _language, _values in _PEARL_072_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_072_TRANSLATIONS["en"])

_PEARL_073_TRANSLATIONS = {
    "en": {
        "pathfinder_login_notice": "This tab integrates the hosted Pathfinder web app with PEARL's map. Pathfinder uses its own ESI login, separate from PEARL ESI. PEARL never reads or stores your Pathfinder/EVE password, cookies or authentication tokens. Your signed-in session is kept only by the dedicated Windows WebView2 browser profile so it can persist between PEARL restarts.",
        "pathfinder_retry": "Retry web component",
        "pathfinder_webview_testing": "Testing the Windows WebView2 component safely...",
        "pathfinder_webview_missing": "The embedded Windows WebView2 component could not be started. Run install_requirements.bat and use Retry web component. PEARL remains usable and the Pathfinder browser profile is left untouched.",
    },
    "pt-BR": {
        "pathfinder_login_notice": "Esta aba integra o aplicativo web hospedado do Pathfinder ao mapa do PEARL. O Pathfinder usa login ESI próprio, separado do ESI do PEARL. O PEARL nunca lê nem salva sua senha do Pathfinder/EVE, cookies ou tokens de autenticação. A sessão conectada fica somente no perfil dedicado do navegador WebView2 do Windows para continuar ativa entre reinícios do PEARL.",
        "pathfinder_retry": "Tentar componente novamente",
        "pathfinder_webview_testing": "Testando com segurança o componente WebView2 do Windows...",
        "pathfinder_webview_missing": "O componente WebView2 integrado do Windows não pôde ser iniciado. Execute install_requirements.bat e use Tentar componente novamente. O restante do PEARL continua disponível e o perfil do navegador Pathfinder não é alterado.",
    },
    "es": {
        "pathfinder_login_notice": "Esta pestaña integra la aplicación web alojada de Pathfinder con el mapa de PEARL. Pathfinder usa su propio inicio de sesión ESI, separado del ESI de PEARL. PEARL nunca lee ni guarda tu contraseña de Pathfinder/EVE, cookies o tokens de autenticación. La sesión queda únicamente en el perfil dedicado del navegador WebView2 de Windows para persistir entre reinicios de PEARL.",
        "pathfinder_retry": "Reintentar componente web",
        "pathfinder_webview_testing": "Probando de forma segura el componente WebView2 de Windows...",
        "pathfinder_webview_missing": "No se pudo iniciar el componente WebView2 integrado de Windows. Ejecuta install_requirements.bat y usa Reintentar componente web. PEARL sigue disponible y el perfil del navegador Pathfinder no se modifica.",
    },
    "fr": {
        "pathfinder_login_notice": "Cet onglet intègre l'application web Pathfinder hébergée à la carte PEARL. Pathfinder utilise sa propre connexion ESI, distincte de l'ESI PEARL. PEARL ne lit ni ne stocke jamais votre mot de passe Pathfinder/EVE, vos cookies ou vos jetons d'authentification. La session reste uniquement dans le profil de navigateur WebView2 Windows dédié afin de persister entre les redémarrages de PEARL.",
        "pathfinder_retry": "Réessayer le composant web",
        "pathfinder_webview_testing": "Test sécurisé du composant WebView2 Windows...",
        "pathfinder_webview_missing": "Le composant WebView2 Windows intégré n'a pas pu démarrer. Exécutez install_requirements.bat puis utilisez Réessayer le composant web. PEARL reste disponible et le profil navigateur Pathfinder n'est pas modifié.",
    },
    "de": {
        "pathfinder_login_notice": "Dieser Tab integriert die gehostete Pathfinder-Webanwendung in die PEARL-Karte. Pathfinder verwendet einen eigenen ESI-Login, getrennt vom PEARL-ESI. PEARL liest oder speichert niemals dein Pathfinder/EVE-Passwort, Cookies oder Authentifizierungs-Tokens. Die Sitzung verbleibt ausschließlich im dedizierten Windows-WebView2-Browserprofil und kann so PEARL-Neustarts überdauern.",
        "pathfinder_retry": "Webkomponente erneut versuchen",
        "pathfinder_webview_testing": "Windows-WebView2-Komponente wird sicher getestet...",
        "pathfinder_webview_missing": "Die integrierte Windows-WebView2-Komponente konnte nicht gestartet werden. Führe install_requirements.bat aus und verwende Webkomponente erneut versuchen. PEARL bleibt nutzbar und das Pathfinder-Browserprofil wird nicht verändert.",
    },
    "it": {
        "pathfinder_login_notice": "Questa scheda integra l'app web Pathfinder ospitata con la mappa PEARL. Pathfinder usa un accesso ESI proprio, separato dall'ESI PEARL. PEARL non legge né salva mai password Pathfinder/EVE, cookie o token di autenticazione. La sessione resta soltanto nel profilo browser WebView2 Windows dedicato per persistere tra i riavvii di PEARL.",
        "pathfinder_retry": "Riprova componente web",
        "pathfinder_webview_testing": "Test sicuro del componente WebView2 di Windows...",
        "pathfinder_webview_missing": "Impossibile avviare il componente WebView2 integrato di Windows. Esegui install_requirements.bat e usa Riprova componente web. PEARL resta disponibile e il profilo browser Pathfinder non viene modificato.",
    },
    "ru": {
        "pathfinder_login_notice": "Эта вкладка интегрирует размещённое веб-приложение Pathfinder с картой PEARL. Pathfinder использует собственный вход ESI, отдельный от ESI PEARL. PEARL никогда не читает и не сохраняет пароль Pathfinder/EVE, cookies или токены аутентификации. Сессия хранится только в отдельном браузерном профиле Windows WebView2 и сохраняется между перезапусками PEARL.",
        "pathfinder_retry": "Повторить запуск веб-компонента",
        "pathfinder_webview_testing": "Безопасная проверка компонента Windows WebView2...",
        "pathfinder_webview_missing": "Встроенный компонент Windows WebView2 не удалось запустить. Выполните install_requirements.bat и нажмите Повторить запуск веб-компонента. PEARL остаётся доступным, а профиль браузера Pathfinder не изменяется.",
    },
    "zh-CN": {
        "pathfinder_login_notice": "此标签页把托管的 Pathfinder Web 应用与 PEARL 地图集成。Pathfinder 使用独立的 ESI 登录，与 PEARL ESI 分开。PEARL 绝不会读取或保存 Pathfinder/EVE 密码、Cookie 或身份验证令牌。登录会话只保留在专用的 Windows WebView2 浏览器配置文件中，以便在 PEARL 重启后继续保持登录。",
        "pathfinder_retry": "重试 Web 组件",
        "pathfinder_webview_testing": "正在安全测试 Windows WebView2 组件...",
        "pathfinder_webview_missing": "无法启动内嵌的 Windows WebView2 组件。请运行 install_requirements.bat，然后使用“重试 Web 组件”。PEARL 的其他功能仍可使用，Pathfinder 浏览器配置文件不会被修改。",
    },
}
for _language, _values in _PEARL_073_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_073_TRANSLATIONS["en"])

_PEARL_078_TRANSLATIONS = {
    "en": {
        "teamwork_sync_escalations": "Add / update 10/10s in current run",
        "teamwork_sync_result": "Current run updated without resetting existing escalations: {added} added, {updated} updated.",
    },
    "pt-BR": {
        "teamwork_sync_escalations": "Adicionar / atualizar 10/10 na run atual",
        "teamwork_sync_result": "Run atualizada sem resetar as escalations existentes: {added} adicionada(s), {updated} atualizada(s).",
    },
}
for _language, _display_name in LANGUAGE_OPTIONS:
    TRANSLATIONS[_language].update(
        _PEARL_078_TRANSLATIONS.get(_language, _PEARL_078_TRANSLATIONS["en"])
    )
EN.update(_PEARL_078_TRANSLATIONS["en"])

# PEARL 0.8.0 integration/UI refinements.  Keep every language dictionary in
# lockstep; languages without a dedicated wording intentionally fall back to
# English rather than exposing untranslated key names in the UI.
_PEARL_080_TRANSLATIONS = {
    "en": {
        "pathfinder_info_title": "About Pathfinder integration",
        "pathfinder_webview_testing": "Welcome to the Pathfinder integrator for PEARL - Loading...",
        "teamwork_add_escalation": "Add escalation",
        "teamwork_add_escalation_prompt": "System for the new escalation:",
        "teamwork_quick_jump": "Quick jump route",
        "teamwork_send_destination": "Send destination",
        "quick_route_auto_show_map": "Open map automatically for quick routes",
        "quick_route_auto_show_map_help": "When a quick route is calculated and the map is attached to PEARL, switch to the map automatically. A detached map stays detached and PEARL does not change tabs.",
        "route_open_cyno": "OPEN CYNO {system}",
        "sequential_route_auto_waiting": "Both route pilots reached the current point. Sending the next route to {target} in {seconds}s...",
        "sequential_route_auto_sending": "Updating the conduit and cyno routes automatically for {target}...",
    },
    "pt-BR": {
        "pathfinder_info_title": "Sobre a integração do Pathfinder",
        "pathfinder_webview_testing": "Bem vindo ao integrador do Pathfinder ao Pearl - Carregando...",
        "teamwork_add_escalation": "Adicionar escalation",
        "teamwork_add_escalation_prompt": "Sistema da nova escalation:",
        "teamwork_quick_jump": "Jump rápido",
        "teamwork_send_destination": "Enviar destino",
        "quick_route_auto_show_map": "Abrir o mapa automaticamente em rotas rápidas",
        "quick_route_auto_show_map_help": "Ao calcular uma rota rápida com o mapa fixado no PEARL, muda automaticamente para a aba do mapa. Se o mapa estiver destacado, ele continua destacado e o PEARL não troca de aba.",
        "route_open_cyno": "OPEN CYNO {system}",
        "sequential_route_auto_waiting": "As duas naves da rota chegaram ao ponto atual. A próxima rota para {target} será enviada em {seconds}s...",
        "sequential_route_auto_sending": "Atualizando automaticamente as rotas da conduit e do cyno para {target}...",
    },
}
for _language, _display_name in LANGUAGE_OPTIONS:
    TRANSLATIONS[_language].update(
        _PEARL_080_TRANSLATIONS.get(_language, _PEARL_080_TRANSLATIONS["en"])
    )
EN.update(_PEARL_080_TRANSLATIONS["en"])


# PEARL 0.8.1 pooled Teamwork credit history and route-cost wording.
_PEARL_081_TRANSLATIONS = {
    "en": {
        "teamwork_history_pending_pool": "Unpaid pooled credit: {count} run(s) · {members} member(s)",
        "teamwork_history_member_investment": "Member cost",
        "teamwork_history_member_credit": "Loot credit",
        "teamwork_history_member_profit": "Recorded profit",
        "teamwork_sale_group": "Pooled credit to pay from the actual net loot sale",
        "teamwork_sale_distribution": "Teamwork FC — Total pooled credit by member",
        "teamwork_settle_sale": "Settle all unpaid credits",
        "teamwork_sale_settled": "{count} run(s) were paid together from the pooled net sale. Per-run member credits remain in history.",
        "route_current_escalation_stop": "★★ {system} ★★ · ESCALATION ALREADY IN CURRENT SYSTEM",
    },
    "pt-BR": {
        "teamwork_history_pending_pool": "Crédito agrupado a pagar: {count} run(s) · {members} membro(s)",
        "teamwork_history_member_investment": "Custo do membro",
        "teamwork_history_member_credit": "Crédito de loot",
        "teamwork_history_member_profit": "Lucro registrado",
        "teamwork_sale_group": "Crédito total a pagar pela venda real líquida do loot",
        "teamwork_sale_distribution": "Teamwork FC — Crédito total agrupado por membro",
        "teamwork_settle_sale": "Quitar todos os créditos pendentes",
        "teamwork_sale_settled": "{count} run(s) foram pagas juntas usando a venda líquida agrupada. Os créditos por jogador/run continuam no histórico.",
        "route_current_escalation_stop": "★★ {system} ★★ · ESCALATION JÁ NO SISTEMA ATUAL",
    },
}
for _language, _display_name in LANGUAGE_OPTIONS:
    TRANSLATIONS[_language].update(
        _PEARL_081_TRANSLATIONS.get(_language, _PEARL_081_TRANSLATIONS["en"])
    )
EN.update(_PEARL_081_TRANSLATIONS["en"])

# PEARL 0.8.2 — UI text audit. These keys replace the remaining user-visible
# literals that bypassed the translation layer (including demo/calibration
# paths, detached native windows, hotkey capture and the startup splash).
_PEARL_082_UI_TRANSLATIONS = {
    "en": {
        "autostart_windows_only": "Start with Windows is available only on Windows.",
        "map_detached_window_title": "PEARL Map",
        "map_detached_move": "•••  MOVE MAP  •••",
        "map_detached_move_tooltip": "Hold and drag this bar to move the detached map.",
        "map_detached_resize_tooltip": "Drag to resize the detached map.",
        "timers_activity_placeholder": "Activity name",
        "timers_system_placeholder": "Optional system",
        "timers_notes_placeholder": "Optional notes",
        "timers_overlay_window_title": "PEARL Timer",
        "timers_overlay_move_tooltip": "Hold and drag this bar to move the floating timer.",
        "timers_overlay_resize_tooltip": "Drag to resize the floating timer.",
        "timers_demo_activity": "Example activity",
        "timers_demo_note_loot_fuel": "Completed with loot and fuel recorded.",
        "timers_demo_note_ansiblex_return": "Two jumps and return through Ansiblex.",
        "timers_demo_note_best_time": "Best time of the session.",
        "timers_demo_note_gates_only": "Gate-only route.",
        "timers_demo_note_reused": "Activity reused from history.",
        "ui_demo_line_placeholder": "Screen test · example field content",
        "ui_demo_multiline_placeholder": "Screen test\nExample content for checking spacing, font size and scrolling.",
        "ui_demo_short_placeholder": "Screen test",
        "ui_demo_seller": "Screen test seller",
        "ui_demo_gate_route": "{system}\n2j · gate-only route",
        "ui_demo_ansiblex_route": "{system}\nAnsiblex + 1 normal gate",
        "ui_demo_cancelled_route": "{system}\nScreen test · cancelled route",
        "ui_demo_row_tooltip": "Screen test · simulated row, never saved.",
        "splash_credit": "100% created with AI · credit to <a href=\"{url}\">Slazanger</a>, creator of SMT, which inspired this application.",
    },
    "pt-BR": {
        "autostart_windows_only": "A opção de iniciar com o Windows está disponível apenas no Windows.",
        "map_detached_window_title": "Mapa do PEARL",
        "map_detached_move": "•••  MOVER MAPA  •••",
        "map_detached_move_tooltip": "Segure e arraste esta barra para mover o mapa destacado.",
        "map_detached_resize_tooltip": "Arraste para redimensionar o mapa destacado.",
        "timers_activity_placeholder": "Nome da atividade",
        "timers_system_placeholder": "Sistema opcional",
        "timers_notes_placeholder": "Observações opcionais",
        "timers_overlay_window_title": "Timer do PEARL",
        "timers_overlay_move_tooltip": "Segure e arraste esta barra para mover o timer destacado.",
        "timers_overlay_resize_tooltip": "Arraste para redimensionar o timer destacado.",
        "timers_demo_activity": "Atividade de exemplo",
        "timers_demo_note_loot_fuel": "Concluída com loot e combustível registrados.",
        "timers_demo_note_ansiblex_return": "Dois saltos e retorno pelo Ansiblex.",
        "timers_demo_note_best_time": "Melhor tempo da sessão.",
        "timers_demo_note_gates_only": "Rota somente por gates.",
        "timers_demo_note_reused": "Atividade reutilizada do histórico.",
        "ui_demo_line_placeholder": "Teste de tela · exemplo de preenchimento",
        "ui_demo_multiline_placeholder": "Teste de tela\nConteúdo de exemplo para conferir espaço, fonte e rolagem.",
        "ui_demo_short_placeholder": "Teste de tela",
        "ui_demo_seller": "Vendedor de teste",
        "ui_demo_gate_route": "{system}\n2j · rota somente por gates",
        "ui_demo_ansiblex_route": "{system}\nAnsiblex + 1 gate normal",
        "ui_demo_cancelled_route": "{system}\nTeste de tela · rota cancelada",
        "ui_demo_row_tooltip": "Teste de tela · linha simulada, nunca salva.",
        "splash_credit": "100% criado com IA · créditos a <a href=\"{url}\">Slazanger</a>, criador do SMT, que inspirou este aplicativo.",
    },
    "es": {
        "autostart_windows_only": "La opción de iniciar con Windows solo está disponible en Windows.",
        "map_detached_window_title": "Mapa de PEARL",
        "map_detached_move": "•••  MOVER MAPA  •••",
        "map_detached_move_tooltip": "Mantén pulsado y arrastra esta barra para mover el mapa separado.",
        "map_detached_resize_tooltip": "Arrastra para cambiar el tamaño del mapa separado.",
        "timers_activity_placeholder": "Nombre de la actividad",
        "timers_system_placeholder": "Sistema opcional",
        "timers_notes_placeholder": "Notas opcionales",
        "timers_overlay_window_title": "Temporizador de PEARL",
        "timers_overlay_move_tooltip": "Mantén pulsado y arrastra esta barra para mover el temporizador flotante.",
        "timers_overlay_resize_tooltip": "Arrastra para cambiar el tamaño del temporizador flotante.",
        "timers_demo_activity": "Actividad de ejemplo",
        "timers_demo_note_loot_fuel": "Completada con loot y combustible registrados.",
        "timers_demo_note_ansiblex_return": "Dos saltos y regreso por Ansiblex.",
        "timers_demo_note_best_time": "Mejor tiempo de la sesión.",
        "timers_demo_note_gates_only": "Ruta solo por gates.",
        "timers_demo_note_reused": "Actividad reutilizada del historial.",
        "ui_demo_line_placeholder": "Prueba de pantalla · contenido de ejemplo",
        "ui_demo_multiline_placeholder": "Prueba de pantalla\nContenido de ejemplo para comprobar espacio, fuente y desplazamiento.",
        "ui_demo_short_placeholder": "Prueba de pantalla",
        "ui_demo_seller": "Vendedor de prueba",
        "ui_demo_gate_route": "{system}\n2j · ruta solo por gates",
        "ui_demo_ansiblex_route": "{system}\nAnsiblex + 1 gate normal",
        "ui_demo_cancelled_route": "{system}\nPrueba de pantalla · ruta cancelada",
        "ui_demo_row_tooltip": "Prueba de pantalla · fila simulada que nunca se guarda.",
        "splash_credit": "100% creado con IA · créditos a <a href=\"{url}\">Slazanger</a>, creador de SMT, que inspiró esta aplicación.",
    },
    "fr": {
        "autostart_windows_only": "Le démarrage avec Windows est disponible uniquement sous Windows.",
        "map_detached_window_title": "Carte PEARL",
        "map_detached_move": "•••  DÉPLACER LA CARTE  •••",
        "map_detached_move_tooltip": "Maintenez et faites glisser cette barre pour déplacer la carte détachée.",
        "map_detached_resize_tooltip": "Faites glisser pour redimensionner la carte détachée.",
        "timers_activity_placeholder": "Nom de l’activité",
        "timers_system_placeholder": "Système facultatif",
        "timers_notes_placeholder": "Notes facultatives",
        "timers_overlay_window_title": "Chronomètre PEARL",
        "timers_overlay_move_tooltip": "Maintenez et faites glisser cette barre pour déplacer le chronomètre flottant.",
        "timers_overlay_resize_tooltip": "Faites glisser pour redimensionner le chronomètre flottant.",
        "timers_demo_activity": "Activité d’exemple",
        "timers_demo_note_loot_fuel": "Terminée avec le loot et le carburant enregistrés.",
        "timers_demo_note_ansiblex_return": "Deux sauts et retour par Ansiblex.",
        "timers_demo_note_best_time": "Meilleur temps de la session.",
        "timers_demo_note_gates_only": "Route uniquement par gates.",
        "timers_demo_note_reused": "Activité réutilisée depuis l’historique.",
        "ui_demo_line_placeholder": "Test d’écran · contenu d’exemple",
        "ui_demo_multiline_placeholder": "Test d’écran\nContenu d’exemple pour vérifier l’espace, la police et le défilement.",
        "ui_demo_short_placeholder": "Test d’écran",
        "ui_demo_seller": "Vendeur de test",
        "ui_demo_gate_route": "{system}\n2j · route uniquement par gates",
        "ui_demo_ansiblex_route": "{system}\nAnsiblex + 1 gate normal",
        "ui_demo_cancelled_route": "{system}\nTest d’écran · route annulée",
        "ui_demo_row_tooltip": "Test d’écran · ligne simulée, jamais enregistrée.",
        "splash_credit": "100 % créé avec l’IA · crédits à <a href=\"{url}\">Slazanger</a>, créateur de SMT, qui a inspiré cette application.",
    },
    "de": {
        "autostart_windows_only": "Der Start mit Windows ist nur unter Windows verfügbar.",
        "map_detached_window_title": "PEARL-Karte",
        "map_detached_move": "•••  KARTE VERSCHIEBEN  •••",
        "map_detached_move_tooltip": "Diese Leiste gedrückt halten und ziehen, um die abgedockte Karte zu verschieben.",
        "map_detached_resize_tooltip": "Ziehen, um die Größe der abgedockten Karte zu ändern.",
        "timers_activity_placeholder": "Name der Aktivität",
        "timers_system_placeholder": "Optionales System",
        "timers_notes_placeholder": "Optionale Notizen",
        "timers_overlay_window_title": "PEARL-Timer",
        "timers_overlay_move_tooltip": "Diese Leiste gedrückt halten und ziehen, um den schwebenden Timer zu verschieben.",
        "timers_overlay_resize_tooltip": "Ziehen, um die Größe des schwebenden Timers zu ändern.",
        "timers_demo_activity": "Beispielaktivität",
        "timers_demo_note_loot_fuel": "Abgeschlossen, Loot und Treibstoff wurden erfasst.",
        "timers_demo_note_ansiblex_return": "Zwei Sprünge und Rückweg über Ansiblex.",
        "timers_demo_note_best_time": "Beste Zeit der Sitzung.",
        "timers_demo_note_gates_only": "Route nur über Gates.",
        "timers_demo_note_reused": "Aktivität aus dem Verlauf wiederverwendet.",
        "ui_demo_line_placeholder": "Bildschirmtest · Beispielinhalt",
        "ui_demo_multiline_placeholder": "Bildschirmtest\nBeispielinhalt zur Prüfung von Platz, Schrift und Bildlauf.",
        "ui_demo_short_placeholder": "Bildschirmtest",
        "ui_demo_seller": "Testverkäufer",
        "ui_demo_gate_route": "{system}\n2j · Route nur über Gates",
        "ui_demo_ansiblex_route": "{system}\nAnsiblex + 1 normales Gate",
        "ui_demo_cancelled_route": "{system}\nBildschirmtest · Route abgebrochen",
        "ui_demo_row_tooltip": "Bildschirmtest · simulierte Zeile, wird nie gespeichert.",
        "splash_credit": "100 % mit KI erstellt · Dank an <a href=\"{url}\">Slazanger</a>, den Entwickler von SMT, das diese Anwendung inspiriert hat.",
    },
    "it": {
        "autostart_windows_only": "L’avvio con Windows è disponibile solo su Windows.",
        "map_detached_window_title": "Mappa PEARL",
        "map_detached_move": "•••  SPOSTA MAPPA  •••",
        "map_detached_move_tooltip": "Tieni premuta e trascina questa barra per spostare la mappa separata.",
        "map_detached_resize_tooltip": "Trascina per ridimensionare la mappa separata.",
        "timers_activity_placeholder": "Nome attività",
        "timers_system_placeholder": "Sistema opzionale",
        "timers_notes_placeholder": "Note opzionali",
        "timers_overlay_window_title": "Timer PEARL",
        "timers_overlay_move_tooltip": "Tieni premuta e trascina questa barra per spostare il timer flottante.",
        "timers_overlay_resize_tooltip": "Trascina per ridimensionare il timer flottante.",
        "timers_demo_activity": "Attività di esempio",
        "timers_demo_note_loot_fuel": "Completata con loot e carburante registrati.",
        "timers_demo_note_ansiblex_return": "Due salti e ritorno tramite Ansiblex.",
        "timers_demo_note_best_time": "Miglior tempo della sessione.",
        "timers_demo_note_gates_only": "Rotta solo tramite gate.",
        "timers_demo_note_reused": "Attività riutilizzata dalla cronologia.",
        "ui_demo_line_placeholder": "Test schermo · contenuto di esempio",
        "ui_demo_multiline_placeholder": "Test schermo\nContenuto di esempio per verificare spazio, caratteri e scorrimento.",
        "ui_demo_short_placeholder": "Test schermo",
        "ui_demo_seller": "Venditore di prova",
        "ui_demo_gate_route": "{system}\n2j · rotta solo tramite gate",
        "ui_demo_ansiblex_route": "{system}\nAnsiblex + 1 gate normale",
        "ui_demo_cancelled_route": "{system}\nTest schermo · rotta annullata",
        "ui_demo_row_tooltip": "Test schermo · riga simulata, mai salvata.",
        "splash_credit": "100% creato con IA · crediti a <a href=\"{url}\">Slazanger</a>, creatore di SMT, che ha ispirato questa applicazione.",
    },
    "ru": {
        "autostart_windows_only": "Автозапуск вместе с Windows доступен только в Windows.",
        "map_detached_window_title": "Карта PEARL",
        "map_detached_move": "•••  ПЕРЕМЕСТИТЬ КАРТУ  •••",
        "map_detached_move_tooltip": "Удерживайте и перетаскивайте эту панель, чтобы переместить отдельную карту.",
        "map_detached_resize_tooltip": "Перетащите, чтобы изменить размер отдельной карты.",
        "timers_activity_placeholder": "Название активности",
        "timers_system_placeholder": "Необязательная система",
        "timers_notes_placeholder": "Необязательные заметки",
        "timers_overlay_window_title": "Таймер PEARL",
        "timers_overlay_move_tooltip": "Удерживайте и перетаскивайте эту панель, чтобы переместить плавающий таймер.",
        "timers_overlay_resize_tooltip": "Перетащите, чтобы изменить размер плавающего таймера.",
        "timers_demo_activity": "Пример активности",
        "timers_demo_note_loot_fuel": "Завершено, лут и топливо записаны.",
        "timers_demo_note_ansiblex_return": "Два прыжка и возврат через Ansiblex.",
        "timers_demo_note_best_time": "Лучшее время за сессию.",
        "timers_demo_note_gates_only": "Маршрут только через гейты.",
        "timers_demo_note_reused": "Активность повторно использована из истории.",
        "ui_demo_line_placeholder": "Тест интерфейса · пример содержимого",
        "ui_demo_multiline_placeholder": "Тест интерфейса\nПример содержимого для проверки места, шрифта и прокрутки.",
        "ui_demo_short_placeholder": "Тест интерфейса",
        "ui_demo_seller": "Тестовый продавец",
        "ui_demo_gate_route": "{system}\n2j · маршрут только через гейты",
        "ui_demo_ansiblex_route": "{system}\nAnsiblex + 1 обычный гейт",
        "ui_demo_cancelled_route": "{system}\nТест интерфейса · маршрут отменён",
        "ui_demo_row_tooltip": "Тест интерфейса · имитационная строка, никогда не сохраняется.",
        "splash_credit": "100% создано с помощью ИИ · благодарность <a href=\"{url}\">Slazanger</a>, создателю SMT, вдохновившего это приложение.",
    },
    "zh-CN": {
        "autostart_windows_only": "随 Windows 启动功能仅在 Windows 上可用。",
        "map_detached_window_title": "PEARL 地图",
        "map_detached_move": "•••  移动地图  •••",
        "map_detached_move_tooltip": "按住并拖动此栏以移动独立地图窗口。",
        "map_detached_resize_tooltip": "拖动以调整独立地图窗口大小。",
        "timers_activity_placeholder": "活动名称",
        "timers_system_placeholder": "可选星系",
        "timers_notes_placeholder": "可选备注",
        "timers_overlay_window_title": "PEARL 计时器",
        "timers_overlay_move_tooltip": "按住并拖动此栏以移动浮动计时器。",
        "timers_overlay_resize_tooltip": "拖动以调整浮动计时器大小。",
        "timers_demo_activity": "示例活动",
        "timers_demo_note_loot_fuel": "已完成，并记录了战利品和燃料。",
        "timers_demo_note_ansiblex_return": "两次跳跃并通过 Ansiblex 返回。",
        "timers_demo_note_best_time": "本次会话最佳用时。",
        "timers_demo_note_gates_only": "仅星门路线。",
        "timers_demo_note_reused": "从历史记录中重新使用的活动。",
        "ui_demo_line_placeholder": "界面测试 · 示例内容",
        "ui_demo_multiline_placeholder": "界面测试\n用于检查空间、字体和滚动的示例内容。",
        "ui_demo_short_placeholder": "界面测试",
        "ui_demo_seller": "测试卖家",
        "ui_demo_gate_route": "{system}\n2j · 仅星门路线",
        "ui_demo_ansiblex_route": "{system}\nAnsiblex + 1 个普通星门",
        "ui_demo_cancelled_route": "{system}\n界面测试 · 路线已取消",
        "ui_demo_row_tooltip": "界面测试 · 模拟行，不会保存。",
        "splash_credit": "100% 由 AI 创建 · 感谢 <a href=\"{url}\">Slazanger</a>，SMT 的作者，本应用受其启发。",
    },
}
for _language, _values in _PEARL_082_UI_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_082_UI_TRANSLATIONS["en"])

# 0.8.2 finishing audit: replace legacy English fallbacks that were still
# visible when using a non-English locale.  Kept in a separate module so the
# completion set can be audited independently from historical release blocks.
from .translations_082 import OVERRIDES as _PEARL_082_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_082_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)

_PEARL_082_DEMO_TRANSLATIONS = {
    "en": {
        "ui_demo_intel_author": "UI test",
        "ui_demo_intel_neutrals": "UI test · neutrals in 3L3N-X, possible gate camp.",
        "ui_demo_intel_clear": "6X7-JO clear · UI test.",
        "ui_demo_intel_fleet": "UI test · fleet reported between UALX-3 and ABE-M2.",
        "ui_demo_intel_ignored": "UI test · message ignored by the status rule.",
        "ui_demo_intel_long": "G1-0UI LOSER18q · UI test with a longer message.",
        "ui_demo_kill_pilot": "UI test {index}",
        "ui_demo_recent_loss": "Recent loss {index}",
    },
    "pt-BR": {
        "ui_demo_intel_author": "Teste de interface",
        "ui_demo_intel_neutrals": "Teste de interface · neutros em 3L3N-X, possível gate camp.",
        "ui_demo_intel_clear": "6X7-JO clear · teste de interface.",
        "ui_demo_intel_fleet": "Teste de interface · frota reportada entre UALX-3 e ABE-M2.",
        "ui_demo_intel_ignored": "Teste de interface · mensagem ignorada pela regra de status.",
        "ui_demo_intel_long": "G1-0UI LOSER18q · teste de interface com uma mensagem mais longa.",
        "ui_demo_kill_pilot": "Teste de interface {index}",
        "ui_demo_recent_loss": "Perda recente {index}",
    },
    "es": {
        "ui_demo_intel_author": "Prueba de interfaz",
        "ui_demo_intel_neutrals": "Prueba de interfaz · neutrales en 3L3N-X, posible gate camp.",
        "ui_demo_intel_clear": "6X7-JO clear · prueba de interfaz.",
        "ui_demo_intel_fleet": "Prueba de interfaz · fleet reportada entre UALX-3 y ABE-M2.",
        "ui_demo_intel_ignored": "Prueba de interfaz · mensaje ignorado por la regla de estado.",
        "ui_demo_intel_long": "G1-0UI LOSER18q · prueba de interfaz con un mensaje más largo.",
        "ui_demo_kill_pilot": "Prueba de interfaz {index}",
        "ui_demo_recent_loss": "Pérdida reciente {index}",
    },
    "fr": {
        "ui_demo_intel_author": "Test d’interface",
        "ui_demo_intel_neutrals": "Test d’interface · neutres dans 3L3N-X, possible gate camp.",
        "ui_demo_intel_clear": "6X7-JO clear · test d’interface.",
        "ui_demo_intel_fleet": "Test d’interface · fleet signalée entre UALX-3 et ABE-M2.",
        "ui_demo_intel_ignored": "Test d’interface · message ignoré par la règle de statut.",
        "ui_demo_intel_long": "G1-0UI LOSER18q · test d’interface avec un message plus long.",
        "ui_demo_kill_pilot": "Test d’interface {index}",
        "ui_demo_recent_loss": "Perte récente {index}",
    },
    "de": {
        "ui_demo_intel_author": "UI-Test",
        "ui_demo_intel_neutrals": "UI-Test · Neutrale in 3L3N-X, mögliches Gatecamp.",
        "ui_demo_intel_clear": "6X7-JO clear · UI-Test.",
        "ui_demo_intel_fleet": "UI-Test · Fleet zwischen UALX-3 und ABE-M2 gemeldet.",
        "ui_demo_intel_ignored": "UI-Test · Nachricht durch Statusregel ignoriert.",
        "ui_demo_intel_long": "G1-0UI LOSER18q · UI-Test mit längerer Nachricht.",
        "ui_demo_kill_pilot": "UI-Test {index}",
        "ui_demo_recent_loss": "Aktueller Verlust {index}",
    },
    "it": {
        "ui_demo_intel_author": "Test interfaccia",
        "ui_demo_intel_neutrals": "Test interfaccia · neutrali in 3L3N-X, possibile gate camp.",
        "ui_demo_intel_clear": "6X7-JO clear · test interfaccia.",
        "ui_demo_intel_fleet": "Test interfaccia · fleet segnalata tra UALX-3 e ABE-M2.",
        "ui_demo_intel_ignored": "Test interfaccia · messaggio ignorato dalla regola di stato.",
        "ui_demo_intel_long": "G1-0UI LOSER18q · test interfaccia con un messaggio più lungo.",
        "ui_demo_kill_pilot": "Test interfaccia {index}",
        "ui_demo_recent_loss": "Perdita recente {index}",
    },
    "ru": {
        "ui_demo_intel_author": "Тест интерфейса",
        "ui_demo_intel_neutrals": "Тест интерфейса · нейтралы в 3L3N-X, возможный gate camp.",
        "ui_demo_intel_clear": "6X7-JO clear · тест интерфейса.",
        "ui_demo_intel_fleet": "Тест интерфейса · между UALX-3 и ABE-M2 сообщена fleet.",
        "ui_demo_intel_ignored": "Тест интерфейса · сообщение проигнорировано правилом статуса.",
        "ui_demo_intel_long": "G1-0UI LOSER18q · тест интерфейса с более длинным сообщением.",
        "ui_demo_kill_pilot": "Тест интерфейса {index}",
        "ui_demo_recent_loss": "Недавняя потеря {index}",
    },
    "zh-CN": {
        "ui_demo_intel_author": "界面测试",
        "ui_demo_intel_neutrals": "界面测试 · 3L3N-X 出现中立，可能有 gate camp。",
        "ui_demo_intel_clear": "6X7-JO clear · 界面测试。",
        "ui_demo_intel_fleet": "界面测试 · UALX-3 与 ABE-M2 之间报告有 fleet。",
        "ui_demo_intel_ignored": "界面测试 · 消息被状态规则忽略。",
        "ui_demo_intel_long": "G1-0UI LOSER18q · 用较长消息进行界面测试。",
        "ui_demo_kill_pilot": "界面测试 {index}",
        "ui_demo_recent_loss": "近期损失 {index}",
    },
}
for _language, _values in _PEARL_082_DEMO_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_082_DEMO_TRANSLATIONS["en"])

# 0.8.2 residual catalog completion for dynamically reached/legacy labels.
from .translations_082_catalog import OVERRIDES as _PEARL_082_CATALOG_OVERRIDES
for _language, _values in _PEARL_082_CATALOG_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)

# Text polish found by the 0.8.2 audit.
_PEARL_082_POLISH = {
    "en": {
        "intel_alert_always": "Always trigger: {systems}",
        "pathfinder_webview_testing": "Welcome to PEARL's Pathfinder integration — loading...",
    },
    "pt-BR": {
        "intel_alert_always": "Sempre alertar: {systems}",
        "pathfinder_webview_testing": "Bem-vindo à integração do Pathfinder com o PEARL — carregando...",
        "map_danger_owners": "Zona de perigo: {jumps} saltos · {names}",
        "map_jumps_suffix": " saltos",
        "preview_crop_title": "Recorte do preview",
        "tab_timers": "Temporizadores",
    },
    "es": {
        "intel_alert_always": "Alertar siempre: {systems}",
        "pathfinder_webview_testing": "Bienvenido a la integración de Pathfinder con PEARL — cargando...",
    },
    "fr": {
        "intel_alert_always": "Toujours déclencher : {systems}",
        "pathfinder_webview_testing": "Bienvenue dans l’intégration Pathfinder de PEARL — chargement...",
        "jump_profile": "Classe de vaisseau de saut :",
        "map_kill_ship": "Vaisseau",
        "navigation_route_mode_required": "Choisissez un mode de route ou un vaisseau capable de sauter avant de calculer. Le groupe de sélection a été ouvert ci-dessous.",
        "navigation_jump_settings_tooltip": "Configure le vaisseau, le personnage cyno, les compétences, le routage hybride et le carburant.",
        "jump_fuel_group": "Vaisseau et calcul du carburant",
        "jump_ship_label": "Vaisseau :",
        "pharolux_warning_body": "Attention ! Utiliser les balises Pharolux sans visibilité sur la destination est dangereux. Soyez prudent et, si possible, faites d’abord passer votre vaisseau cyno avant de faire sauter les autres. Lisez attentivement la destination afin de ne pas sauter vers le mauvais Pharolux.",
        "navigation_cyno_route_unavailable": "Route cyno indisponible : le vaisseau cyno ne peut pas suivre un tronçon en jump drive. Il doit atteindre chaque destination d’abord par gates/Ansiblex ou utiliser un raccourci Pharolux valide.",
        "map_cyno_travel_tooltip": "Logistique cyno : {start} → {end} via {travel}\nLe cyno voyage indépendamment en avance et doit allumer le cyno à la prochaine destination de saut avant que le vaisseau de saut ou le groupe conduit se déplace.",
        "show_full_escalation_route_help": "Désactivé par défaut : la carte n’affiche que le tronçon actuel. Lorsque le vaisseau conduit atteint l’escalation actuelle, PEARL passe au tronçon suivant et envoie la nouvelle route aux personnages configurés. Activez cette option pour afficher tous les tronçons à la fois ; l’envoi des routes vers EVE reste séquentiel.",
        "tab_timers": "Minuteries",
    },
    "de": {
        "intel_alert_always": "Immer auslösen: {systems}",
        "pathfinder_webview_testing": "Willkommen bei der Pathfinder-Integration in PEARL — wird geladen...",
    },
    "it": {
        "intel_alert_always": "Attiva sempre: {systems}",
        "pathfinder_webview_testing": "Benvenuto nell’integrazione Pathfinder di PEARL — caricamento...",
    },
    "ru": {
        "intel_alert_always": "Всегда срабатывать: {systems}",
        "pathfinder_webview_testing": "Добро пожаловать в интеграцию Pathfinder с PEARL — загрузка...",
        "lite_mode_label": "Облегчённый режим",
        "lite_mode_title": "Облегчённый режим PEARL",
    },
    "zh-CN": {
        "intel_alert_always": "始终触发：{systems}",
        "pathfinder_webview_testing": "欢迎使用 PEARL 的 Pathfinder 集成 — 正在加载...",
    },
}
for _language, _values in _PEARL_082_POLISH.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_082_POLISH["en"])

# PEARL 0.8.3 — reusable Preview hotkeys/crops/layouts and online-only source lists.
from .translations_083 import OVERRIDES as _PEARL_083_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_083_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_083_TRANSLATION_OVERRIDES["en"])

# PEARL 0.8.5 — Teamwork settlements/receipts and final map/preview UX polish.
from .translations_085 import OVERRIDES as _PEARL_085_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_085_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_085_TRANSLATION_OVERRIDES["en"])

# PEARL 0.8.6 — EVE Mail-safe Teamwork receipts and guided market-monitor setup.
from .translations_086 import OVERRIDES as _PEARL_086_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_086_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_086_TRANSLATION_OVERRIDES["en"])

# PEARL 0.8.9 — Jump Freighter fuel skill and compact updater highlights.
from .translations_089 import OVERRIDES as _PEARL_089_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_089_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_089_TRANSLATION_OVERRIDES["en"])


# PEARL 0.8.10 — independent A→B/escalation origins and safer Preview foreground refresh.
from .translations_0810 import OVERRIDES as _PEARL_0810_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_0810_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_0810_TRANSLATION_OVERRIDES["en"])

# PEARL 0.9.0 — regional-gate jump shortcuts, static map resources and Industrial Works shell.
from .translations_090 import OVERRIDES as _PEARL_090_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_090_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_090_TRANSLATION_OVERRIDES["en"])

# PEARL 0.9.3 — first recursive Industrial Works production-chain planner.
from .translations_091 import OVERRIDES as _PEARL_091_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_091_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_091_TRANSLATION_OVERRIDES["en"])


# PEARL 0.9.3 — grouped Industrial Works shopping-list and construction views.
from .translations_093 import OVERRIDES as _PEARL_093_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_093_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_093_TRANSLATION_OVERRIDES["en"])


# PEARL 0.9.4 — compact production workspace and optional ESI asset comparison.
from .translations_094 import OVERRIDES as _PEARL_094_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_094_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_094_TRANSLATION_OVERRIDES["en"])


# PEARL 0.9.6 — station profiles, ESI production skills and inventory-aware chain pruning.
from .translations_095 import OVERRIDES as _PEARL_095_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_095_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_095_TRANSLATION_OVERRIDES["en"])


# PEARL 0.9.6 — compact industrial tables, station/rig presets and mining calculator.
from .translations_096 import OVERRIDES as _PEARL_096_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_096_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_096_TRANSLATION_OVERRIDES["en"])

# PEARL 0.9.8 — strict mining sources, regional availability and asynchronous industrial calculations.
from .translations_097 import OVERRIDES as _PEARL_097_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_097_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_097_TRANSLATION_OVERRIDES["en"])

# PEARL 0.9.8 — deterministic mining sources, gas decompression and quiet background refresh.
from .translations_098 import OVERRIDES as _PEARL_098_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_098_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_098_TRANSLATION_OVERRIDES["en"])


# PEARL 1.0.0 — wheel-safe Industrial Works controls and clearer production labels.
from .translations_099 import OVERRIDES as _PEARL_099_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_099_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_099_TRANSLATION_OVERRIDES["en"])

# PEARL 1.0.0 — Industrialist workspace, physical production locations and logistics.
from .translations_100 import OVERRIDES as _PEARL_100_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_100_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_100_TRANSLATION_OVERRIDES["en"])


# PEARL 1.0.4 — truthful stock values and explicit CCP ESI asset-cache notice.
from .translations_103 import OVERRIDES as _PEARL_103_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_103_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_103_TRANSLATION_OVERRIDES["en"])
<<<<<<< HEAD

# PEARL 1.0.9 — copied Locations importer and Teamwork bulk-run controls.
from .translations_108 import OVERRIDES as _PEARL_108_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_108_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_108_TRANSLATION_OVERRIDES["en"])

# PEARL 1.0.11 — organized Location preview, outside-region offers and environmental map overlays.
from .translations_1010 import OVERRIDES as _PEARL_1010_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_1010_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_1010_TRANSLATION_OVERRIDES["en"])

# PEARL 1.0.11 — connected tactical-map icon language for Incursions, storms and Thera/Turnur.
from .translations_1011 import OVERRIDES as _PEARL_1011_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_1011_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_1011_TRANSLATION_OVERRIDES["en"])

# PEARL 1.1.0 — tactical icon calibration, active-system focus and mouse-only Preview thumbnails.
from .translations_1012 import OVERRIDES as _PEARL_1012_TRANSLATION_OVERRIDES
for _language, _values in _PEARL_1012_TRANSLATION_OVERRIDES.items():
    TRANSLATIONS[_language].update(_values)
EN.update(_PEARL_1012_TRANSLATION_OVERRIDES["en"])
=======
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
