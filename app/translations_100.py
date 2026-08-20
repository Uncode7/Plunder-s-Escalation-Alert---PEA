from __future__ import annotations

# PEARL 1.0.0 — Industrialist workspace, physical production locations,
# blueprint/job ESI integration and logistics.
OVERRIDES: dict[str, dict[str, str]] = {
    "en": {
        "industrial_logistics": "Logistics",
        "industrial_copy_logistics": "Copy logistics",
        "industrial_logistics_item": "Item",
        "industrial_logistics_quantity": "Quantity",
        "industrial_logistics_from": "From",
        "industrial_logistics_to": "To",
        "industrial_logistics_source": "Source",
        "industrial_logistics_volume": "Volume",
        "industrial_logistics_empty": "No transfer between configured production locations is required by the current plan.",
        "industrial_logistics_summary": "{transfers} transfer line(s) · {volume} m³ to haul between configured locations.",
        "industrial_logistics_source_stock": "Owned stock",
        "industrial_logistics_source_job": "Active ESI job",
        "industrial_logistics_source_planned": "Planned production",
        "industrial_category_station_warehouse": "Production location + category warehouse:",
        "industrial_profile_manual_override": "Override official structure bonuses",
        "industrial_profile_manual_override_tooltip": "Enable manual values for the selected structure. Disable it to use PEARL's built-in official structure bonuses.",
        "industrial_profile_restore_official": "Restore official values",
        "industrial_profile_facility_tax": "Facility tax:",
        "industrial_profile_facility_tax_tooltip": "Saved per physical station for cost planning. It does not alter blueprint material quantities.",
        "industrial_scope_industry_relogin": "ESI industry: reconnect for {scopes}",
        "industrial_scope_industry_ready": "Blueprint status {blueprints} · Job status {jobs}",
        "industrial_market_summary": "Jita • Economic materials: {cost} | ISK still needed: {missing} | Sale: {sale} | Gross material spread: {sign}{margin}",
        "industrial_market_tooltip": "Jita 4-4 estimate. Economic materials values every leaf input even when you already own it; ISK still needed values only the uncovered inputs. Facility/job fees, invention, taxes and hauling are not yet included in this figure.",
    },
    "pt-BR": {
        "industrial_logistics": "Logística",
        "industrial_copy_logistics": "Copiar logística",
        "industrial_logistics_item": "Objeto",
        "industrial_logistics_quantity": "Quantidade",
        "industrial_logistics_from": "Origem",
        "industrial_logistics_to": "Destino",
        "industrial_logistics_source": "Fonte",
        "industrial_logistics_volume": "Volume (m³)",
        "industrial_logistics_empty": "O plano atual não exige transferência entre os locais de produção configurados.",
        "industrial_logistics_summary": "{transfers} linha(s) de transferência · {volume} m³ para transportar entre os locais configurados.",
        "industrial_logistics_source_stock": "Estoque próprio",
        "industrial_logistics_source_job": "Job ESI ativo",
        "industrial_logistics_source_planned": "Produção planejada",
        "industrial_category_station_warehouse": "Local de produção + armazém da categoria:",
        "industrial_profile_manual_override": "Sobrescrever bônus oficiais da estrutura",
        "industrial_profile_manual_override_tooltip": "Ativa valores manuais para a estrutura selecionada. Desative para usar os bônus oficiais internos do PEARL.",
        "industrial_profile_restore_official": "Restaurar valores oficiais",
        "industrial_profile_facility_tax": "Taxa da instalação:",
        "industrial_profile_facility_tax_tooltip": "Fica salva por estação física para o planejamento de custos. Não altera as quantidades de materiais dos blueprints.",
        "industrial_scope_industry_relogin": "ESI industrial: reconecte para {scopes}",
        "industrial_scope_industry_ready": "Projetos {blueprints} · Trabalhos {jobs}",
        "industrial_market_summary": "Jita • Valor econômico dos materiais: {cost} | ISK ainda necessário: {missing} | Venda: {sale} | Margem bruta de materiais: {sign}{margin}",
        "industrial_market_tooltip": "Estimativa de Jita 4-4. Valor econômico dos materiais atribui preço a todas as entradas-base, inclusive as que você já possui; ISK ainda necessário considera somente o que falta. Taxas de instalação/jobs, invention, impostos e transporte ainda não entram neste valor.",
    },
    "es": {
        "industrial_logistics": "Logística", "industrial_copy_logistics": "Copiar logística", "industrial_logistics_item": "Objeto", "industrial_logistics_quantity": "Cantidad", "industrial_logistics_from": "Origen", "industrial_logistics_to": "Destino", "industrial_logistics_source": "Fuente", "industrial_logistics_volume": "Volumen",
        "industrial_logistics_empty": "El plan actual no requiere transferencias entre las ubicaciones de producción configuradas.", "industrial_logistics_summary": "{transfers} línea(s) de transferencia · {volume} m³ para transportar entre ubicaciones.", "industrial_logistics_source_stock": "Stock propio", "industrial_logistics_source_job": "Trabajo ESI activo", "industrial_logistics_source_planned": "Producción planificada",
        "industrial_category_station_warehouse": "Ubicación de producción + almacén de categoría:", "industrial_profile_manual_override": "Sobrescribir bonificaciones oficiales", "industrial_profile_manual_override_tooltip": "Activa valores manuales para la estructura seleccionada. Desactívalo para usar las bonificaciones oficiales guardadas por PEARL.", "industrial_profile_restore_official": "Restaurar valores oficiales", "industrial_profile_facility_tax": "Impuesto de instalación:", "industrial_profile_facility_tax_tooltip": "Se guarda por estación física para planificar costes. No altera los materiales de los blueprints.", "industrial_scope_industry_relogin": "ESI industrial: reconecta para {scopes}", "industrial_scope_industry_ready": "Planos {blueprints} · Trabajos {jobs}",
        "industrial_market_summary": "Jita • Valor económico de materiales: {cost} | ISK aún necesario: {missing} | Venta: {sale} | Margen bruto de materiales: {sign}{margin}", "industrial_market_tooltip": "Estimación de Jita 4-4. El valor económico incluye todos los materiales base aunque ya los poseas; ISK aún necesario solo valora lo que falta. Aún no incluye costes de instalación/trabajos, invención, impuestos ni transporte.",
    },
    "fr": {
        "industrial_logistics": "Logistique", "industrial_copy_logistics": "Copier la logistique", "industrial_logistics_item": "Objet", "industrial_logistics_quantity": "Quantité", "industrial_logistics_from": "Origine", "industrial_logistics_to": "Destination", "industrial_logistics_source": "Origine", "industrial_logistics_volume": "Volume (m³)",
        "industrial_logistics_empty": "Le plan actuel ne nécessite aucun transfert entre les sites de production configurés.", "industrial_logistics_summary": "{transfers} ligne(s) de transfert · {volume} m³ à transporter entre les sites.", "industrial_logistics_source_stock": "Stock possédé", "industrial_logistics_source_job": "Job ESI actif", "industrial_logistics_source_planned": "Production planifiée",
        "industrial_category_station_warehouse": "Site de production + stock de la catégorie :", "industrial_profile_manual_override": "Remplacer les bonus officiels", "industrial_profile_manual_override_tooltip": "Active des valeurs manuelles pour la structure sélectionnée. Désactivez pour utiliser les bonus officiels enregistrés dans PEARL.", "industrial_profile_restore_official": "Restaurer les valeurs officielles", "industrial_profile_facility_tax": "Taxe de l'installation :", "industrial_profile_facility_tax_tooltip": "Enregistrée par station physique pour la planification des coûts. Ne modifie pas les matériaux des blueprints.", "industrial_scope_industry_relogin": "ESI industriel : reconnectez pour {scopes}", "industrial_scope_industry_ready": "Plans {blueprints} · Tâches {jobs}",
        "industrial_market_summary": "Jita • Valeur économique des matériaux : {cost} | ISK encore requis : {missing} | Vente : {sale} | Marge brute matériaux : {sign}{margin}", "industrial_market_tooltip": "Estimation Jita 4-4. La valeur économique attribue un prix à tous les intrants de base, même ceux déjà possédés ; ISK encore requis ne valorise que le manque. Frais de job, invention, taxes et transport ne sont pas encore inclus.",
    },
    "de": {
        "industrial_logistics": "Logistik", "industrial_copy_logistics": "Logistik kopieren", "industrial_logistics_item": "Gegenstand", "industrial_logistics_quantity": "Menge", "industrial_logistics_from": "Von", "industrial_logistics_to": "Nach", "industrial_logistics_source": "Quelle", "industrial_logistics_volume": "Volumen",
        "industrial_logistics_empty": "Der aktuelle Plan erfordert keinen Transfer zwischen den konfigurierten Produktionsorten.", "industrial_logistics_summary": "{transfers} Transferzeile(n) · {volume} m³ zwischen den Orten zu transportieren.", "industrial_logistics_source_stock": "Eigener Bestand", "industrial_logistics_source_job": "Aktiver ESI-Job", "industrial_logistics_source_planned": "Geplante Produktion",
        "industrial_category_station_warehouse": "Produktionsort + Kategorienlager:", "industrial_profile_manual_override": "Offizielle Strukturboni überschreiben", "industrial_profile_manual_override_tooltip": "Aktiviert manuelle Werte für die gewählte Struktur. Deaktivieren, um PEARLs hinterlegte offizielle Boni zu verwenden.", "industrial_profile_restore_official": "Offizielle Werte wiederherstellen", "industrial_profile_facility_tax": "Anlagensteuer:", "industrial_profile_facility_tax_tooltip": "Wird pro physischem Standort für die Kostenplanung gespeichert. Blueprint-Materialmengen werden nicht verändert.", "industrial_scope_industry_relogin": "Industrie-ESI: für {scopes} neu verbinden", "industrial_scope_industry_ready": "Baupläne {blueprints} · Aufträge {jobs}",
        "industrial_market_summary": "Jita • Wirtschaftlicher Materialwert: {cost} | Noch benötigte ISK: {missing} | Verkauf: {sale} | Brutto-Materialspanne: {sign}{margin}", "industrial_market_tooltip": "Jita-4-4-Schätzung. Der wirtschaftliche Materialwert bewertet alle Basiseingaben, auch vorhandene; Noch benötigte ISK bewertet nur fehlende Eingaben. Job-/Anlagengebühren, Erfindung, Steuern und Transport sind noch nicht enthalten.",
    },
    "it": {
        "industrial_logistics": "Logistica", "industrial_copy_logistics": "Copia logistica", "industrial_logistics_item": "Oggetto", "industrial_logistics_quantity": "Quantità", "industrial_logistics_from": "Origine", "industrial_logistics_to": "Destinazione", "industrial_logistics_source": "Fonte", "industrial_logistics_volume": "Volume (m³)",
        "industrial_logistics_empty": "Il piano attuale non richiede trasferimenti tra le sedi di produzione configurate.", "industrial_logistics_summary": "{transfers} riga/e di trasferimento · {volume} m³ da trasportare tra le sedi.", "industrial_logistics_source_stock": "Scorte possedute", "industrial_logistics_source_job": "Job ESI attivo", "industrial_logistics_source_planned": "Produzione pianificata",
        "industrial_category_station_warehouse": "Sede produzione + magazzino categoria:", "industrial_profile_manual_override": "Sovrascrivi bonus ufficiali", "industrial_profile_manual_override_tooltip": "Abilita valori manuali per la struttura selezionata. Disabilita per usare i bonus ufficiali memorizzati da PEARL.", "industrial_profile_restore_official": "Ripristina valori ufficiali", "industrial_profile_facility_tax": "Tassa struttura:", "industrial_profile_facility_tax_tooltip": "Salvata per stazione fisica per la pianificazione dei costi. Non modifica i materiali dei blueprint.", "industrial_scope_industry_relogin": "ESI industriale: riconnetti per {scopes}", "industrial_scope_industry_ready": "Blueprint {blueprints} · Job {jobs}",
        "industrial_market_summary": "Jita • Valore economico materiali: {cost} | ISK ancora necessari: {missing} | Vendita: {sale} | Margine lordo materiali: {sign}{margin}", "industrial_market_tooltip": "Stima Jita 4-4. Il valore economico valuta tutti gli input base anche se già posseduti; ISK ancora necessari valuta solo ciò che manca. Costi job/struttura, invention, tasse e trasporto non sono ancora inclusi.",
    },
    "ru": {
        "industrial_logistics": "Логистика", "industrial_copy_logistics": "Копировать логистику", "industrial_logistics_item": "Предмет", "industrial_logistics_quantity": "Количество", "industrial_logistics_from": "Откуда", "industrial_logistics_to": "Куда", "industrial_logistics_source": "Источник", "industrial_logistics_volume": "Объём",
        "industrial_logistics_empty": "Текущий план не требует перевозок между настроенными производственными площадками.", "industrial_logistics_summary": "Строк перевозки: {transfers} · {volume} м³ между площадками.", "industrial_logistics_source_stock": "Свой запас", "industrial_logistics_source_job": "Активная ESI-задача", "industrial_logistics_source_planned": "Планируемое производство",
        "industrial_category_station_warehouse": "Производство + склад категории:", "industrial_profile_manual_override": "Переопределить официальные бонусы", "industrial_profile_manual_override_tooltip": "Включает ручные значения для выбранной структуры. Выключите, чтобы использовать официальные бонусы PEARL.", "industrial_profile_restore_official": "Восстановить официальные значения", "industrial_profile_facility_tax": "Налог сооружения:", "industrial_profile_facility_tax_tooltip": "Сохраняется для физической станции для расчёта затрат. Не меняет количество материалов blueprint.", "industrial_scope_industry_relogin": "Промышленный ESI: переподключите для {scopes}", "industrial_scope_industry_ready": "Чертежи {blueprints} · Задания {jobs}",
        "industrial_market_summary": "Jita • Экономическая стоимость материалов: {cost} | Ещё нужно ISK: {missing} | Продажа: {sale} | Валовая маржа материалов: {sign}{margin}", "industrial_market_tooltip": "Оценка Jita 4-4. Экономическая стоимость учитывает все базовые материалы, включая уже имеющиеся; Ещё нужно ISK — только недостающее. Стоимость jobs/сооружения, invention, налоги и перевозка пока не включены.",
    },
    "zh-CN": {
        "industrial_logistics": "物流", "industrial_copy_logistics": "复制物流", "industrial_logistics_item": "物品", "industrial_logistics_quantity": "数量", "industrial_logistics_from": "来源地", "industrial_logistics_to": "目的地", "industrial_logistics_source": "来源", "industrial_logistics_volume": "体积",
        "industrial_logistics_empty": "当前计划无需在已配置的生产地点之间转运。", "industrial_logistics_summary": "{transfers} 条转运 · 共 {volume} m³ 需要在地点之间运输。", "industrial_logistics_source_stock": "已有库存", "industrial_logistics_source_job": "进行中的 ESI 作业", "industrial_logistics_source_planned": "计划生产",
        "industrial_category_station_warehouse": "生产地点 + 分类仓库：", "industrial_profile_manual_override": "覆盖官方建筑加成", "industrial_profile_manual_override_tooltip": "为所选建筑启用手动数值。关闭后使用 PEARL 内置的官方建筑加成。", "industrial_profile_restore_official": "恢复官方数值", "industrial_profile_facility_tax": "设施税：", "industrial_profile_facility_tax_tooltip": "按实际地点保存，用于成本规划，不会改变蓝图材料数量。", "industrial_scope_industry_relogin": "工业 ESI：请为 {scopes} 重新连接", "industrial_scope_industry_ready": "蓝图 {blueprints} · 作业 {jobs}",
        "industrial_market_summary": "Jita • 材料经济价值：{cost} | 仍需 ISK：{missing} | 售价：{sale} | 材料毛差额：{sign}{margin}", "industrial_market_tooltip": "Jita 4-4 估算。材料经济价值会给所有基础投入计价，包括已有库存；仍需 ISK 只计算缺口。设施/作业费用、发明、税费和运输尚未计入。",
    },
}

# Final 1.0.0 Industrialist market-cost wording. Keeping this as a compact
# overlay makes the placeholders identical in every locale and avoids changing
# historical translation overlays.
_MARKET_100 = {
    "en": {
        "industrial_market_summary": "Jita • Materials: {cost} | Jobs: {jobs} | ISK to finish: {cash} | Sale: {sale} | Gross: {sign}{margin}",
        "industrial_market_tooltip": "Jita 4-4 estimate. Materials value every base input, including stock you already own. Job fees use CCP adjusted prices for EIV, the current system cost index, the structure cost bonus, facility tax and the 4% SCC surcharge. PEARL assumes an Omega clone here. Invention, hauling and sales/broker taxes are not included.",
        "industrial_market_job_fee_partial": "Some job-fee inputs are unavailable for the selected locations, so the displayed job cost is only a partial estimate.",
    },
    "pt-BR": {
        "industrial_market_summary": "Jita • Materiais: {cost} | Jobs: {jobs} | ISK para concluir: {cash} | Venda: {sale} | Bruto: {sign}{margin}",
        "industrial_market_tooltip": "Estimativa de Jita 4-4. Materiais atribui valor a todas as entradas-base, inclusive ao estoque que você já possui. As taxas de job usam os preços ajustados da CCP para EIV, o índice de custo atual do sistema, o bônus de custo da estrutura, a taxa da instalação e a sobretaxa SCC de 4%. O PEARL assume clone Omega aqui. Invention, transporte e impostos/taxas de venda não estão incluídos.",
        "industrial_market_job_fee_partial": "Alguns dados necessários para a taxa dos jobs não estão disponíveis nos locais selecionados, então o custo de jobs mostrado é apenas uma estimativa parcial.",
    },
    "es": {
        "industrial_market_summary": "Jita • Materiales: {cost} | Trabajos: {jobs} | ISK para terminar: {cash} | Venta: {sale} | Bruto: {sign}{margin}",
        "industrial_market_tooltip": "Estimación de Jita 4-4. Materiales valora todos los insumos base, incluso el stock que ya posees. Los costes de trabajo usan precios ajustados CCP para EIV, el índice de coste del sistema, la bonificación de coste de la estructura, el impuesto de instalación y el recargo SCC del 4%. PEARL asume clon Omega. No incluye invención, transporte ni impuestos/comisiones de venta.",
        "industrial_market_job_fee_partial": "Faltan algunos datos de coste de trabajo para las ubicaciones elegidas, por lo que el coste mostrado es una estimación parcial.",
    },
    "fr": {
        "industrial_market_summary": "Jita • Matériaux : {cost} | Jobs : {jobs} | ISK à terminer : {cash} | Vente : {sale} | Brut : {sign}{margin}",
        "industrial_market_tooltip": "Estimation Jita 4-4. Les matériaux valorisent tous les intrants de base, y compris le stock déjà possédé. Les frais de job utilisent les prix ajustés CCP pour l'EIV, l'indice de coût du système, le bonus de coût de la structure, la taxe de l'installation et la surcharge SCC de 4 %. PEARL suppose un clone Omega. Invention, transport et taxes/frais de vente ne sont pas inclus.",
        "industrial_market_job_fee_partial": "Certaines données de frais de job manquent pour les sites sélectionnés ; le coût affiché n'est donc qu'une estimation partielle.",
    },
    "de": {
        "industrial_market_summary": "Jita • Materialien: {cost} | Jobs: {jobs} | ISK bis fertig: {cash} | Verkauf: {sale} | Brutto: {sign}{margin}",
        "industrial_market_tooltip": "Jita-4-4-Schätzung. Materialien bewertet alle Basiseingaben einschließlich bereits vorhandener Bestände. Jobkosten verwenden CCP-adjustierte Preise für EIV, den aktuellen Systemkostenindex, den Struktur-Kostenbonus, die Anlagensteuer und den SCC-Aufschlag von 4 %. PEARL nimmt hier einen Omega-Klon an. Invention, Transport sowie Verkaufs-/Brokergebühren sind nicht enthalten.",
        "industrial_market_job_fee_partial": "Für die gewählten Orte fehlen einige Jobkostendaten; die angezeigten Jobkosten sind daher nur eine Teilschätzung.",
    },
    "it": {
        "industrial_market_summary": "Jita • Materiali: {cost} | Job: {jobs} | ISK per completare: {cash} | Vendita: {sale} | Lordo: {sign}{margin}",
        "industrial_market_tooltip": "Stima Jita 4-4. Materiali valorizza tutti gli input base, comprese le scorte già possedute. I costi dei job usano prezzi aggiustati CCP per EIV, indice di costo del sistema, bonus costo struttura, tassa struttura e sovrattassa SCC del 4%. PEARL assume un clone Omega. Invention, trasporto e tasse/commissioni di vendita non sono inclusi.",
        "industrial_market_job_fee_partial": "Mancano alcuni dati per i costi dei job nelle sedi selezionate, quindi il costo mostrato è solo una stima parziale.",
    },
    "ru": {
        "industrial_market_summary": "Jita • Материалы: {cost} | Jobs: {jobs} | ISK до завершения: {cash} | Продажа: {sale} | Валовая: {sign}{margin}",
        "industrial_market_tooltip": "Оценка Jita 4-4. Материалы оценивают все базовые ресурсы, включая уже имеющиеся. Стоимость jobs использует скорректированные CCP цены для EIV, текущий индекс стоимости системы, бонус сооружения, налог объекта и 4% SCC. PEARL предполагает Omega-клон. Invention, перевозка и налоги/комиссии продажи не включены.",
        "industrial_market_job_fee_partial": "Для выбранных мест отсутствует часть данных стоимости jobs, поэтому показанная сумма является частичной оценкой.",
    },
    "zh-CN": {
        "industrial_market_summary": "Jita • 材料：{cost} | 作业：{jobs} | 完工所需 ISK：{cash} | 售价：{sale} | 毛差额：{sign}{margin}",
        "industrial_market_tooltip": "Jita 4-4 估算。材料会给所有基础投入计价，包括已有库存。作业费用使用 CCP 调整价格计算 EIV，并考虑当前系统成本指数、建筑成本加成、设施税和 4% SCC 附加费。此处 PEARL 按 Omega 克隆计算。不包含发明、运输以及销售/经纪税费。",
        "industrial_market_job_fee_partial": "所选地点缺少部分作业费用数据，因此当前显示的作业成本只是部分估算。",
    },
}
for _locale, _values in _MARKET_100.items():
    OVERRIDES[_locale].update(_values)

_BUILD_100 = {
<<<<<<< HEAD
    "en": ("This version was compiled using Python {version}. Python 3.13 is the recommended build runtime for PEARL 1.1.0.", "This copy is running from source using Python {version}. Python 3.13 is the recommended build runtime for PEARL 1.1.0."),
    "pt-BR": ("Esta versão foi compilada usando Python {version}. Para o PEARL 1.1.0 é recomendado compilar usando Python 3.13.", "Esta cópia está sendo executada pelo source usando Python {version}. Para o PEARL 1.1.0 é recomendado usar Python 3.13."),
    "es": ("Esta versión fue compilada con Python {version}. Para PEARL 1.1.0 se recomienda usar Python 3.13.", "Esta copia se está ejecutando desde el código fuente con Python {version}. Para PEARL 1.1.0 se recomienda usar Python 3.13."),
    "fr": ("Cette version a été compilée avec Python {version}. Python 3.13 est recommandé pour compiler PEARL 1.1.0.", "Cette copie est exécutée depuis les sources avec Python {version}. Python 3.13 est recommandé pour PEARL 1.1.0."),
    "de": ("Diese Version wurde mit Python {version} kompiliert. Für PEARL 1.1.0 wird Python 3.13 als Build-Laufzeit empfohlen.", "Diese Kopie wird aus dem Quellcode mit Python {version} ausgeführt. Für PEARL 1.1.0 wird Python 3.13 empfohlen."),
    "it": ("Questa versione è stata compilata con Python {version}. Per PEARL 1.1.0 è consigliato Python 3.13.", "Questa copia viene eseguita dal sorgente con Python {version}. Per PEARL 1.1.0 è consigliato Python 3.13."),
    "ru": ("Эта версия собрана с Python {version}. Для сборки PEARL 1.1.0 рекомендуется Python 3.13.", "Эта копия запущена из исходного кода с Python {version}. Для PEARL 1.1.0 рекомендуется Python 3.13."),
    "zh-CN": ("此版本使用 Python {version} 编译。PEARL 1.1.0 建议使用 Python 3.13 进行构建。", "此副本正在使用 Python {version} 从源代码运行。PEARL 1.1.0 建议使用 Python 3.13。"),
=======
    "en": ("This version was compiled using Python {version}. Python 3.13 is the recommended build runtime for PEARL 1.0.6.", "This copy is running from source using Python {version}. Python 3.13 is the recommended build runtime for PEARL 1.0.6."),
    "pt-BR": ("Esta versão foi compilada usando Python {version}. Para o PEARL 1.0.6 é recomendado compilar usando Python 3.13.", "Esta cópia está sendo executada pelo source usando Python {version}. Para o PEARL 1.0.6 é recomendado usar Python 3.13."),
    "es": ("Esta versión fue compilada con Python {version}. Para PEARL 1.0.6 se recomienda usar Python 3.13.", "Esta copia se está ejecutando desde el código fuente con Python {version}. Para PEARL 1.0.6 se recomienda usar Python 3.13."),
    "fr": ("Cette version a été compilée avec Python {version}. Python 3.13 est recommandé pour compiler PEARL 1.0.6.", "Cette copie est exécutée depuis les sources avec Python {version}. Python 3.13 est recommandé pour PEARL 1.0.6."),
    "de": ("Diese Version wurde mit Python {version} kompiliert. Für PEARL 1.0.6 wird Python 3.13 als Build-Laufzeit empfohlen.", "Diese Kopie wird aus dem Quellcode mit Python {version} ausgeführt. Für PEARL 1.0.6 wird Python 3.13 empfohlen."),
    "it": ("Questa versione è stata compilata con Python {version}. Per PEARL 1.0.6 è consigliato Python 3.13.", "Questa copia viene eseguita dal sorgente con Python {version}. Per PEARL 1.0.6 è consigliato Python 3.13."),
    "ru": ("Эта версия собрана с Python {version}. Для сборки PEARL 1.0.6 рекомендуется Python 3.13.", "Эта копия запущена из исходного кода с Python {version}. Для PEARL 1.0.6 рекомендуется Python 3.13."),
    "zh-CN": ("此版本使用 Python {version} 编译。PEARL 1.0.6 建议使用 Python 3.13 进行构建。", "此副本正在使用 Python {version} 从源代码运行。PEARL 1.0.6 建议使用 Python 3.13。"),
>>>>>>> 657e1fe0736b1367d1ad4f51486905f1f3bdd8f4
}
for _locale, (_frozen, _source) in _BUILD_100.items():
    OVERRIDES[_locale]["build_python_warning_body_frozen"] = _frozen
    OVERRIDES[_locale]["build_python_warning_body_source"] = _source
