@php
    $preparedCount = count(array_filter($channels, static fn(array $channel): bool => is_array($channel['draft'] ?? null)));
    $requirements = [
        'destination' => 'Definir o endereço de destino do anúncio',
        'search_terms' => 'Selecionar e revisar os termos de pesquisa',
        'audience_settings' => 'Definir as configurações de público',
        'creative_asset' => 'Selecionar a imagem ou o vídeo do anúncio',
        'tracking' => 'Definir a medição de resultados',
        'ad_content' => 'Revisar o conteúdo e o formato do anúncio',
    ];
@endphp
<!doctype html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="robots" content="noindex,nofollow">
    <meta name="referrer" content="no-referrer">
    <title>Rascunhos de campanhas · Imagine Performance AI</title>
    <style>
        *{box-sizing:border-box}
        body{margin:0;background:#f7f8fa;color:#20262b;font:16px/1.6 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
        a{color:#754200;text-underline-offset:3px}
        header,main,footer{width:min(1120px,100%);margin:auto;padding:24px}
        header{display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap;border-bottom:1px solid #e1e5e9}
        .brand{color:#20262b;font-size:28px;font-weight:800;letter-spacing:-1px}
        .brand span{color:#f9941d}
        .brand small{display:block;font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#606b75}
        header nav{display:flex;gap:20px;flex-wrap:wrap;font-size:14px}
        main{padding-top:32px}
        h1{font-size:clamp(28px,5vw,40px);line-height:1.15;letter-spacing:-.035em;margin:0 0 12px}
        h2{font-size:24px;line-height:1.25;letter-spacing:-.02em;margin:0}
        h3{font-size:16px;line-height:1.4;margin:0 0 12px}
        p{margin:0 0 16px}
        .intro{max-width:760px;color:#53616d}
        .eyebrow{font-size:12px;font-weight:750;letter-spacing:.08em;text-transform:uppercase;color:#754200;margin-bottom:10px}
        .notice{background:#fff2db;border:1px solid #eed5aa;border-radius:12px;padding:16px 20px;margin:24px 0;color:#64491d;font-size:14px}
        .notice strong{display:block;color:#463516;margin-bottom:2px}
        .notice p{margin:0}
        .summary{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;margin:28px 0 18px}
        .summary p{margin:0;color:#53616d;font-size:14px}
        .summary strong{font-size:16px;color:#20262b}
        .revision{display:inline-flex;gap:6px;border:1px solid #dce2e8;border-radius:8px;padding:7px 11px;background:#fff;font-size:13px;color:#53616d}
        .draft-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;align-items:start}
        .draft-card{min-width:0;background:#fff;border:1px solid #dfe5ea;border-radius:16px;overflow:hidden;scroll-margin-top:20px}
        .draft-head{padding:24px;border-bottom:1px solid #edf0f3}
        .draft-title{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;margin-bottom:16px}
        .draft-icon{display:grid;place-items:center;width:42px;height:42px;border:1px solid #e1e6ec;border-radius:12px;background:#f7f9fb;color:#405364;font-weight:750;font-size:21px;flex:0 0 auto}
        .channel-meta{font-size:13px;color:#606b75;margin:5px 0 0}
        .badge{display:inline-flex;align-items:center;gap:7px;border-radius:999px;padding:5px 11px;font-size:12px;font-weight:700;line-height:1.5}
        .badge::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor;flex:0 0 6px}
        .badge-pending{background:#f0f3f6;color:#52616f}
        .badge-draft{background:#eaf1fa;color:#245c88}
        .draft-body{padding:24px}
        .budget-label{font-size:13px;color:#606b75;margin:0 0 3px}
        .budget-value{font-size:28px;font-weight:750;letter-spacing:-.035em;margin:0 0 3px;line-height:1.25}
        .budget-note{font-size:12px;color:#606b75;margin:0 0 24px}
        .section-title{font-size:12px;letter-spacing:.045em;text-transform:uppercase;color:#606b75;margin-bottom:12px}
        .ad-preview{border:1px solid #dce3eb;border-radius:12px;overflow:hidden;margin-bottom:24px;background:#fff}
        .preview-label{padding:10px 16px;background:#f7f9fb;border-bottom:1px solid #e6ebf0;color:#606b75;font-size:12px;margin:0}
        .ad-copy{padding:20px}
        .ad-headline{font-size:20px;line-height:1.4;letter-spacing:-.015em;color:#214f82;font-weight:700;margin:0 0 12px;overflow-wrap:anywhere;white-space:pre-wrap}
        .ad-text{font-size:14px;color:#475560;overflow-wrap:anywhere;white-space:pre-wrap}
        .preview-cta{display:inline-block;background:#fff0d9;color:#754200;font-size:13px;font-weight:700;padding:7px 12px;border-radius:7px}
        .destination-note{padding:12px 16px;margin:0;border-top:1px solid #e6ebf0;color:#606b75;font-size:12px}
        .details{margin:0 0 24px}
        .details dt{font-size:12px;font-weight:700;color:#606b75;margin-top:14px}
        .details dd{margin:3px 0 0;font-size:14px;color:#354452;white-space:pre-wrap;overflow-wrap:anywhere}
        .requirements{border:1px solid #eed5aa;border-radius:12px;padding:18px;background:#fffbf4}
        .requirements h3{color:#614720;margin-bottom:10px}
        .requirements ul{padding-left:18px;margin:0;color:#614720;font-size:13px}
        .requirements li+li{margin-top:7px}
        .draft-foot{padding:18px 24px;border-top:1px solid #edf0f3;color:#606b75;font-size:12px}
        .draft-foot p{margin:0}
        .pending-copy{padding:20px;background:#f7f9fb;border-radius:12px;color:#53616d;font-size:14px}
        .pending-copy strong{display:block;color:#20262b;margin-bottom:6px}
        .pending-copy p{margin:0 0 12px}
        .pending-copy a{font-weight:700}
        .empty-state{padding:28px;border:1px solid #dfe5ea;background:#fff;border-radius:12px}
        footer{font-size:12px;color:#606b75;padding-top:24px;padding-bottom:32px}
        footer p{margin:0}
        a:focus-visible{outline:3px solid #075c9e;outline-offset:4px}
        @media(max-width:760px){header,main,footer{padding-left:18px;padding-right:18px}.draft-grid{grid-template-columns:1fr}.draft-head,.draft-body,.draft-foot{padding-left:20px;padding-right:20px}.notice{padding:16px}.summary{align-items:flex-start}header nav{gap:14px}.ad-copy{padding:16px}}
    </style>
</head>
<body>
<header>
    <div class="brand">imagine<span>.</span><small>Performance AI</small></div>
    <nav aria-label="Navegação do pedido">
        <a href="{{ route('portal.preview.f423.channel-plans', ['id' => $orderId]) }}">Ver planos por canal</a>
        <a href="{{ url('/_preview/portal/shop/orders/'.$orderId) }}">Voltar ao pedido</a>
    </nav>
</header>
<main>
    <p class="eyebrow">Do plano ao anúncio</p>
    <h1>Rascunhos de campanhas</h1>
    <p class="intro">Veja a primeira proposta de anúncio e o que ainda precisa ser definido em cada canal. O conteúdo parte do briefing que você revisou.</p>
    <aside class="notice" aria-label="Rascunhos de demonstração">
        <strong>Homologação · Rascunhos internos</strong>
        <p>Esta prévia usa dados demonstrativos e permanece em preparação. Os anúncios não foram enviados às plataformas, publicados ou cobrados.</p>
    </aside>

    <div class="summary">
        <div>
            <p><strong id="channel-draft-summary">{{ $preparedCount }} de {{ count($channels) }} {{ count($channels) === 1 ? 'rascunho preparado' : 'rascunhos preparados' }}</strong></p>
            <p>Cada rascunho depende da aprovação do plano do próprio canal.</p>
        </div>
        <span class="revision">Revisão do pedido <strong>{{ $revision }}</strong></span>
    </div>

    <div class="draft-grid">
        @forelse($channels as $provider => $channel)
            @php
                $draft = $channel['draft'] ?? null;
                $hasDraft = is_array($draft);
                $planApproved = ($channel['plan_approved'] ?? false) === true;
                $definition = $hasDraft ? $draft['definition'] : null;
                $statusLabel = $hasDraft ? 'Rascunho interno' : ($planApproved ? 'Aguardando preparação' : 'Aguardando aprovação do plano');
            @endphp
            <article class="draft-card" id="channel-draft-{{ $provider }}" data-channel-draft="{{ $provider }}" aria-labelledby="draft-title-{{ $provider }}">
                <div class="draft-head">
                    <div class="draft-title">
                        <div>
                            <h2 id="draft-title-{{ $provider }}">{{ $channel['label'] }}</h2>
                            <p class="channel-meta">{{ $provider === 'google_ads' ? 'Anúncio de pesquisa' : 'Facebook e Instagram' }}</p>
                        </div>
                        <span class="draft-icon" aria-hidden="true">{{ $provider === 'google_ads' ? 'G' : 'M' }}</span>
                    </div>
                    <span class="badge {{ $hasDraft ? 'badge-draft' : 'badge-pending' }}" data-draft-status="{{ $provider }}">{{ $statusLabel }}</span>
                </div>
                <div class="draft-body">
                    <p class="budget-label">Investimento total previsto para este canal</p>
                    <p class="budget-value">R$ {{ number_format($channel['media_cents'] / 100, 2, ',', '.') }}</p>
                    <p class="budget-note">Valor registrado no pedido de demonstração. Ainda não aplicado em anúncios.</p>
                    @if($hasDraft)
                        <h3 class="section-title">Prévia do anúncio</h3>
                        <section class="ad-preview" aria-label="Prévia de anúncio de {{ $channel['label'] }}">
                            <p class="preview-label">Modelo de demonstração · conteúdo em revisão</p>
                            <div class="ad-copy">
                                <h3 class="ad-headline" data-draft-headline="{{ $provider }}">{{ $definition['ad_headline'] }}</h3>
                                <p class="ad-text" data-draft-text="{{ $provider }}">{{ $definition['ad_text'] }}</p>
                                <span class="preview-cta">{{ $definition['call_to_action'] }}</span>
                            </div>
                            <p class="destination-note">Endereço de destino a definir.</p>
                        </section>

                        <dl class="details">
                            <dt>Nome da campanha</dt><dd data-draft-name="{{ $provider }}">{{ $definition['name'] }}</dd>
                            <dt>Objetivo</dt><dd data-draft-objective="{{ $provider }}">{{ $definition['objective'] }}</dd>
                            <dt>Público informado no briefing</dt><dd data-draft-audience="{{ $provider }}">{{ $definition['audience'] }}</dd>
                            <dt>{{ $provider === 'google_ads' ? 'Grupo de anúncios' : 'Conjunto de anúncios' }}</dt><dd>{{ $definition['group_name'] }}</dd>
                            <dt>Materiais informados</dt><dd data-draft-materials="{{ $provider }}">{{ $definition['materials_note'] }}</dd>
                        </dl>

                        <section class="requirements" aria-labelledby="requirements-title-{{ $provider }}">
                            <h3 id="requirements-title-{{ $provider }}">O que falta revisar</h3>
                            <ul data-draft-requirements="{{ $provider }}">
                                @foreach($definition['review_requirements'] as $requirement)
                                    <li>{{ $requirements[$requirement] }}</li>
                                @endforeach
                            </ul>
                        </section>
                    @else
                        <div class="pending-copy">
                            <strong>{{ $planApproved ? 'O plano foi aprovado e o rascunho ainda será preparado.' : 'Revise o plano deste canal para continuar.' }}</strong>
                            <p>{{ $planApproved ? 'A proposta aparecerá aqui quando estiver pronta para consulta.' : 'A aprovação de outro canal não libera este rascunho.' }}</p>
                            <a href="{{ route('portal.preview.f423.channel-plans', ['id' => $orderId]) }}#channel-title-{{ $provider }}">Ver plano de {{ $channel['label'] }}</a>
                        </div>
                    @endif
                </div>
                @if($hasDraft)
                    <div class="draft-foot"><p>Rascunho versão {{ $draft['draft_version'] }} · Plano versão {{ $draft['plan_version'] }}. Conteúdo preparado a partir do briefing aprovado e disponível apenas para consulta.</p></div>
                @endif
            </article>
        @empty
            <section class="empty-state"><h2>Nenhum canal disponível</h2><p>Volte ao pedido para conferir os canais selecionados.</p></section>
        @endforelse
    </div>
</main>
<footer><p>Imagine Performance AI · Ambiente de homologação</p></footer>
</body>
</html>
