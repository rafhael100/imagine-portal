@php
    $approvedCount = 0;
    foreach ($channels as $channel) {
        $candidate = $channel['plan'] ?? null;
        if (is_array($candidate)
            && ($candidate['buyer_plan_approved'] ?? false) === true
            && ($candidate['plan_approval_state'] ?? null) === 'synthetic_buyer_approved') {
            $approvedCount++;
        }
    }
    $actions = [
        'review_search_terms_only' => [
            'title' => 'Revisar os termos de pesquisa',
            'description' => 'Avaliar quais buscas se aproximam do objetivo do briefing e preparar sugestões para a próxima revisão do plano.',
        ],
        'review_creative_audience_only' => [
            'title' => 'Revisar os criativos e o público',
            'description' => 'Avaliar a mensagem dos anúncios e o público previsto para preparar sugestões alinhadas ao objetivo do briefing.',
        ],
    ];
@endphp
<!doctype html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="robots" content="noindex,nofollow">
    <title>Planos por canal · Imagine Performance AI</title>
    <style>
        *{box-sizing:border-box}
        body{margin:0;background:#f7f8fa;color:#20262b;font:16px/1.6 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
        a{color:#754200;text-underline-offset:3px}
        button,input{font:inherit}
        header,main,footer{width:min(1120px,100%);margin:auto;padding:24px}
        header{display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap;border-bottom:1px solid #e1e5e9}
        .brand{color:#20262b;font-size:28px;font-weight:800;letter-spacing:-1px}
        .brand span{color:#f9941d}
        .brand small{display:block;font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#606b75}
        main{padding-top:32px}
        h1{font-size:clamp(28px,5vw,40px);line-height:1.15;letter-spacing:-.035em;margin:0 0 12px}
        h2{font-size:24px;line-height:1.25;letter-spacing:-.02em;margin:0}
        h3{font-size:17px;line-height:1.4;margin:0 0 8px}
        p{margin:0 0 16px}
        .intro{max-width:720px;color:#53616d}
        .eyebrow{font-size:12px;font-weight:750;letter-spacing:.08em;text-transform:uppercase;color:#754200;margin-bottom:10px}
        .notice{display:flex;gap:14px;align-items:flex-start;background:#fff2db;border:1px solid #eed5aa;border-radius:12px;padding:16px 20px;margin:24px 0}
        .notice p{margin:0;color:#64491d;font-size:14px}
        .notice strong{display:block;color:#463516;margin-bottom:2px}
        .notice svg{flex:0 0 20px;margin-top:3px;color:#875000}
        .summary{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;margin:28px 0 18px}
        .summary p{margin:0;color:#53616d;font-size:14px}
        .summary strong{font-size:16px;color:#20262b}
        .revision{display:inline-flex;gap:6px;align-items:center;border:1px solid #dce2e8;border-radius:8px;padding:7px 11px;background:#fff;font-size:13px;color:#53616d}
        .channel-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;align-items:stretch}
        .channel-card{display:flex;flex-direction:column;min-width:0;background:#fff;border:1px solid #dfe5ea;border-radius:16px;overflow:hidden}
        .channel-head{padding:24px 24px 20px;border-bottom:1px solid #edf0f3}
        .channel-title{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;margin-bottom:16px}
        .channel-icon{display:grid;place-items:center;width:42px;height:42px;border:1px solid #e1e6ec;border-radius:12px;background:#f7f9fb;color:#405364;font-weight:750;font-size:21px;flex:0 0 auto}
        .channel-meta{font-size:13px;color:#606b75;margin:5px 0 0}
        .badge{display:inline-flex;align-items:center;gap:7px;border-radius:999px;padding:5px 11px;font-size:12px;font-weight:700;line-height:1.5}
        .badge::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor;flex:0 0 6px}
        .badge-pending{background:#f0f3f6;color:#52616f}
        .badge-review{background:#fff0d9;color:#81500a}
        .badge-approved{background:#eaf5ee;color:#24683e}
        .channel-body{padding:24px;flex:1}
        .budget-label{font-size:13px;color:#606b75;margin:0 0 3px}
        .budget-value{font-size:28px;font-weight:750;letter-spacing:-.035em;margin:0 0 3px;line-height:1.25}
        .budget-note{font-size:12px;color:#606b75;margin:0 0 24px}
        .proposal{background:#f7f9fb;border:1px solid #e6ebf0;border-radius:12px;padding:18px;margin-bottom:22px}
        .proposal p{font-size:14px;color:#53616d;margin:0}
        .sample-label{font-size:12px;font-weight:700;color:#606b75;text-transform:uppercase;letter-spacing:.045em;margin:0 0 10px}
        .metrics{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0 0 12px}
        .metrics div{border:1px solid #e6ebf0;border-radius:10px;padding:12px 10px;min-width:0}
        .metrics dt{font-size:11px;color:#606b75;overflow-wrap:anywhere}
        .metrics dd{font-size:22px;font-weight:700;line-height:1.4;margin:0;font-variant-numeric:tabular-nums}
        .sample-note{color:#606b75;font-size:12px;margin:0}
        .pending-copy{padding:20px;background:#f7f9fb;border-radius:12px;color:#53616d;font-size:14px}
        .pending-copy strong{display:block;color:#20262b;margin-bottom:5px}
        .pending-copy p{margin:0}
        .channel-review{border-top:1px solid #edf0f3;padding:22px 24px 24px}
        .approval-check{display:flex;align-items:flex-start;gap:10px;font-size:13px;line-height:1.6;color:#475560;cursor:pointer;margin-bottom:16px}
        .approval-check input{accent-color:#ba6500;width:18px;height:18px;flex:0 0 18px;margin:2px 0 0}
        .approve-button{width:100%;border:1px solid #e48313;background:#f9941d;color:#2d210d;border-radius:9px;padding:12px 15px;font-size:14px;font-weight:750;cursor:pointer;line-height:1.5}
        .approve-button:hover{background:#f6a43d}
        .approved-message{color:#24683e;font-size:14px;margin:0}
        .approved-message strong{display:block;margin-bottom:3px}
        .draft-next{margin-top:14px;padding-top:14px;border-top:1px solid #e6ebf0;font-size:13px}
        .draft-next p{margin:0 0 7px;color:#53616d}
        .draft-next a{display:inline-block;font-weight:700}
        .quiet-message{font-size:13px;color:#606b75;margin:0}
        .empty-state{padding:28px;border:1px solid #dfe5ea;background:#fff;border-radius:12px}
        .errors{border:1px solid #edc6c2;background:#fff4f3;border-radius:12px;padding:18px 20px;margin:20px 0;color:#8c2920}
        .errors h2{font-size:17px}
        .errors ul{margin:8px 0 0;padding-left:20px}
        footer{font-size:12px;color:#606b75;padding-top:8px;padding-bottom:32px}
        footer p{margin:0}
        a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #075c9e;outline-offset:4px}
        @media(max-width:760px){header,main,footer{padding-left:18px;padding-right:18px}.channel-grid{grid-template-columns:1fr}.channel-head,.channel-body,.channel-review{padding-left:20px;padding-right:20px}.notice{padding:16px}.summary{align-items:flex-start}}
        @media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
    </style>
</head>
<body>
<header>
    <div class="brand">imagine<span>.</span><small>Performance AI</small></div>
    <nav aria-label="Navegação do pedido">
        <a href="{{ url('/_preview/portal/shop/orders/'.$orderId) }}">Voltar ao pedido</a>
    </nav>
</header>
<main>
    <p class="eyebrow">Planejamento de mídia</p>
    <h1>Planos por canal</h1>
    <p class="intro">Confira a proposta e acompanhe a aprovação de cada canal do seu pedido. Cada plano tem sua própria revisão.</p>

    <aside class="notice" aria-label="Ambiente de demonstração">
        <svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7v1"/></svg>
        <p><strong>Homologação · Dados demonstrativos</strong>As amostras abaixo servem para revisar esta experiência. A aprovação fica registrada na demonstração e não publica anúncios nem gera cobranças.</p>
    </aside>

    @if($errors->any())
        <section class="errors" role="alert" aria-labelledby="review-errors-title">
            <h2 id="review-errors-title">Confira a aprovação</h2>
            <ul>@foreach($errors->all() as $error)<li>{{ $error }}</li>@endforeach</ul>
        </section>
    @endif

    <div class="summary">
        <div>
            <p><strong id="channel-approval-summary">{{ $approvedCount }} de {{ count($channels) }} {{ count($channels) === 1 ? 'plano aprovado' : 'planos aprovados' }}</strong></p>
            <p>A aprovação de um canal não aprova os demais.</p>
        </div>
        <span class="revision">Revisão do pedido <strong>{{ $revision }}</strong></span>
    </div>

    <div class="channel-grid">
        @forelse($channels as $provider => $channel)
            @php
                $plan = $channel['plan'] ?? null;
                $hasPlan = is_array($plan);
                $approved = $hasPlan
                    && ($plan['buyer_plan_approved'] ?? false) === true
                    && ($plan['plan_approval_state'] ?? null) === 'synthetic_buyer_approved';
                $reviewable = $hasPlan && ($plan['state'] ?? null) === 'awaiting_separate_approval';
                $analysisReady = ($channel['decision_state'] ?? null) === 'internal_review_only';
                $action = $hasPlan ? ($actions[$plan['proposed_action'] ?? ''] ?? null) : null;
                $hasDraft = $approved && is_array($channel['draft'] ?? null);
                $badgeClass = $approved ? 'badge-approved' : ($reviewable ? 'badge-review' : 'badge-pending');
                $statusLabel = $approved ? 'Plano aprovado' : ($reviewable ? 'Aguardando sua aprovação' : ($analysisReady ? 'Plano em preparação' : 'Aguardando análise'));
            @endphp
            <article class="channel-card" data-channel="{{ $provider }}" aria-labelledby="channel-title-{{ $provider }}">
                <div class="channel-head">
                    <div class="channel-title">
                        <div>
                            <h2 id="channel-title-{{ $provider }}">{{ $channel['label'] }}</h2>
                            <p class="channel-meta">{{ $provider === 'meta_ads' ? 'Facebook e Instagram' : 'Pesquisa e intenção de busca' }}</p>
                        </div>
                        <span class="channel-icon" aria-hidden="true">{{ $provider === 'meta_ads' ? 'M' : 'G' }}</span>
                    </div>
                    <span class="badge {{ $badgeClass }}" data-channel-status="{{ $provider }}">{{ $statusLabel }}</span>
                </div>
                <div class="channel-body">
                    <p class="budget-label">Investimento previsto em mídia</p>
                    <p class="budget-value">R$ {{ number_format($channel['media_cents'] / 100, 2, ',', '.') }}</p>
                    <p class="budget-note">Referência registrada no pedido de demonstração.</p>

                    @if($hasPlan)
                        <section class="proposal" aria-labelledby="proposal-title-{{ $provider }}">
                            <h3 id="proposal-title-{{ $provider }}">{{ $action['title'] ?? 'Proposta em revisão' }}</h3>
                            <p>{{ $action['description'] ?? 'A equipe está preparando a descrição desta proposta para revisão.' }}</p>
                        </section>
                        <p class="sample-label">Amostra demonstrativa</p>
                        <dl class="metrics" aria-label="Amostra demonstrativa de {{ $channel['label'] }}">
                            <div><dt>Impressões</dt><dd>{{ number_format($plan['sample_impressions'], 0, ',', '.') }}</dd></div>
                            <div><dt>Cliques</dt><dd>{{ number_format($plan['sample_clicks'], 0, ',', '.') }}</dd></div>
                            <div><dt>Conversões</dt><dd>{{ number_format($plan['sample_conversions'], 0, ',', '.') }}</dd></div>
                        </dl>
                        <p class="sample-note">Dados fictícios para esta revisão. Não representam resultados de campanhas.</p>
                        <p class="sample-note">Plano versão {{ $plan['plan_version'] }} · diagnóstico versão {{ $plan['diagnostic_version'] }}</p>
                    @else
                        <div class="pending-copy">
                            <strong>{{ $analysisReady ? 'O plano deste canal está em preparação.' : 'A análise deste canal ainda está pendente.' }}</strong>
                            <p>A proposta aparecerá aqui quando estiver disponível para a sua revisão. Os demais canais mantêm suas próprias etapas.</p>
                        </div>
                    @endif
                </div>
                <div class="channel-review">
                    @if($approved)
                        <p class="approved-message" role="status"><strong>Esta versão do plano foi aprovada.</strong>A aprovação está registrada somente para {{ $channel['label'] }}.</p>
                        <div class="draft-next">
                            <p data-channel-draft-status="{{ $provider }}">{{ $hasDraft ? 'Rascunho interno disponível para consulta.' : 'Próxima etapa: preparar o rascunho deste canal.' }}</p>
                            <a data-channel-draft-link="{{ $provider }}" href="{{ route('portal.preview.f423.channel-drafts', ['id' => $orderId]) }}#channel-draft-{{ $provider }}">{{ $hasDraft ? 'Ver rascunho de '.$channel['label'] : 'Acompanhar preparação do rascunho' }}</a>
                        </div>
                    @elseif($reviewable && $action !== null)
                        <form method="post" action="{{ route('portal.preview.f423.channel-plan-approve', ['id' => $orderId, 'provider' => $provider]) }}" data-channel-approval="{{ $provider }}">
                            @csrf
                            <input type="hidden" name="order_revision" value="{{ $revision }}">
                            <input type="hidden" name="plan_version" value="{{ $plan['plan_version'] }}">
                            <input type="hidden" name="plan_fingerprint" value="{{ $plan['plan_fingerprint'] }}">
                            <label class="approval-check" for="ack-plan-{{ $provider }}">
                                <input type="checkbox" id="ack-plan-{{ $provider }}" name="ack_plan" value="1" required>
                                <span>Li e aprovo esta versão do plano de {{ $channel['label'] }} para a demonstração.</span>
                            </label>
                            <button class="approve-button" type="submit">Aprovar plano {{ $channel['label'] }}</button>
                        </form>
                    @else
                        <p class="quiet-message">A aprovação será liberada quando o plano estiver disponível.</p>
                    @endif
                </div>
            </article>
        @empty
            <section class="empty-state"><h2>Nenhum canal disponível</h2><p>Volte ao pedido para conferir os canais selecionados.</p></section>
        @endforelse
    </div>
</main>
<footer><p>Imagine Performance AI · Ambiente de homologação</p></footer>
</body>
</html>
