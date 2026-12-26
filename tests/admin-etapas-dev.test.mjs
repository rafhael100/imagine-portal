import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { runInNewContext } from 'node:vm';

const dir = new URL('../dev/admin-etapas/', import.meta.url);
const read = file => readFileSync(new URL(file, dir), 'utf8');
const first = () => ({ email: 'equipe@example.test', password: 'exemplo-descartavel' });
const proof = 'a'.repeat(64);

// Exercita o JS real com serviços, relógio e auxiliares da tela simulados.
// O ensaio completo do DOM e da navegação fica em dev/admin-etapas/navegador.cjs.
function screen(reply) {
  const state = { calls: [], started: 0, timer: null, controls: [{}, {}], error: {} };
  const section = {
    setAttribute(name, value) { state[name] = value; },
    querySelectorAll() { return state.controls; }
  };
  const context = {
    mode: 'access',
    field: name => '<input name="' + name + '">',
    otp: '<input name="code">',
    btn: (_cmd, label) => label,
    ico: () => '',
    link: (_url, label) => label,
    $: selector => {
      if (selector === '[data-etapa]') return section;
      if (selector === '#adminErrorDev') return state.error;
      return { focus() { state.focus = selector; } };
    },
    login() { state.html = context.adminFormDev(); },
    start() { state.started++; },
    api(act, data) {
      state.calls.push([act, { ...data }]);
      if (act === 'adminPasswordDev') return reply ? reply() : { proof, expiresIn: 180 };
      if (act === 'adminCodeDev') return { ok: data.code === '123456' };
      if (act === 'adminCancelDev') return { cancelled: true };
      throw Error('Operação fora do teste');
    },
    setTimeout(fn, ms) { return state.timer = { fn, ms }; },
    clearTimeout(timer) { if (timer === state.timer) state.timer = null; }
  };
  runInNewContext(read('etapas.js'), context, { filename: 'etapas.js' });
  context.login();
  return Object.assign(state, { submit: context.submitAdminDev, cancel: context.returnAdminDev });
}

test('Admin Dev | pede só a senha e o e-mail antes de exibir o código', async () => {
  const ui = screen();
  assert.match(ui.html, /name="email"/);
  assert.match(ui.html, /name="password"/);
  assert.doesNotMatch(ui.html, /name="code"/);
  const fields = { ...first(), code: 'ignorado' };
  await ui.submit(fields);
  assert.deepEqual(ui.calls, [['adminPasswordDev', first()]]);
  assert.ok(!('password' in fields));
  assert.equal(ui.started, 0);
  assert.match(ui.html, /name="code"/);
  assert.doesNotMatch(ui.html, /name="(?:password|email)"|exemplo-descartavel/);
  assert.equal(ui.focus, '#login [name=code]');
  const second = { code: '123456', ...first() };
  await ui.submit(second);
  assert.deepEqual(ui.calls[1], ['adminCodeDev', { proof, code: '123456' }]);
  assert.ok(!('code' in second));
  assert.equal(ui.started, 1);
  assert.equal(ui.timer, null);
});

test('Admin Dev | senha recusada ou confirmação inválida mantém a etapa inicial', async () => {
  for (const reply of [
    () => { throw Error('interno'); },
    () => ({ proof: '', expiresIn: 180 }),
    () => ({ proof, expiresIn: 0 })
  ]) {
    const ui = screen(reply);
    const fields = first();
    await ui.submit(fields);
    assert.doesNotMatch(ui.html, /name="code"/);
    assert.match(ui.error.textContent, /Confira o e-mail/);
    assert.ok(!('password' in fields));
    assert.equal(ui.timer, null);
    assert.equal(ui.started, 0);
  }
});

test('Admin Dev | código recusado, cancelamento e expiração exigem nova senha', async () => {
  for (const reason of ['recusa', 'cancelamento', 'prazo']) {
    const ui = screen();
    await ui.submit(first());
    assert.equal(ui.timer.ms, 180000);
    if (reason === 'recusa') {
      await ui.submit({ code: '000000' });
      assert.match(ui.error.textContent, /Código incorreto/);
    } else if (reason === 'cancelamento') {
      await ui.cancel();
      assert.deepEqual(ui.calls[1], ['adminCancelDev', { proof }]);
    } else {
      ui.timer.fn();
      assert.match(ui.error.textContent, /prazo do código terminou/);
    }
    assert.equal(ui.started, 0);
    assert.equal(ui.timer, null);
    assert.match(ui.html, /name="password"/);
    assert.doesNotMatch(ui.html, /name="code"/);
    await ui.submit(first());
    assert.equal(ui.calls.at(-1)[0], 'adminPasswordDev');
  }
});

test('Admin Dev | duplo clique mantém uma única validação em andamento', async () => {
  const pending = Promise.withResolvers();
  const ui = screen(() => pending.promise);
  const firstSubmit = ui.submit(first());
  assert.equal(ui['aria-busy'], 'true');
  assert.ok(ui.controls.every(c => c.disabled));
  await ui.submit(first());
  assert.equal(ui.calls.length, 1);
  pending.resolve({ proof, expiresIn: 180 });
  await firstSubmit;
  assert.equal(ui['aria-busy'], 'false');
  assert.ok(ui.controls.every(c => !c.disabled));
  assert.match(ui.html, /name="code"/);
});

// Testes opcionais para quem roda o Portal sem os interpretadores da Conta.
// A suíte privada com o serviço completo continua restrita ao ambiente de homologação.
function isolated(t, command, args, input) {
  const result = spawnSync(command, args, {
    cwd: fileURLToPath(dir), input, encoding: 'utf8', timeout: 20000,
    env: { PATH: process.env.PATH, LANG: 'C.UTF-8' }
  });
  if (result.error?.code === 'ENOENT') {
    t.skip(command + ' indisponível');
    return null;
  }
  assert.ifError(result.error);
  assert.equal(result.status, 0, result.stderr);
  return result;
}

test('Admin Dev | verifica o adaptador PHP com identidade fictícia', t => {
  const part = read('identidade.php');
  assert.ok(part.startsWith('<?php\n'));
  const script = read('test_identidade.php').replace('/* INSERIR_IDENTIDADE */', () => part.slice(6));
  const result = isolated(t, 'php', [], script);
  if (result) assert.equal(result.stdout.trim(), 'OK');
});

test('Admin Dev | confere manifesto, ambiente, montagem e reversão com simulações', t => {
  const result = isolated(t, 'python3', ['-IB', '-m', 'unittest', 'discover', '-s', '.', '-p', 'test_*.py']);
  if (result) assert.match(result.stderr, /Ran [1-9]\d* tests/);
});
