// Vérification locale avec Chrome ou Edge, sans dépendance npm ni port ouvert.
import {spawn} from "node:child_process";
import assert from "node:assert/strict";
import {existsSync, mkdtempSync, writeFileSync} from "node:fs";
import {resolve, join} from "node:path";
import {pathToFileURL} from "node:url";
import {once} from "node:events";

const fichier = resolve(process.argv[2] || "");
assert(fichier.endsWith("index.html") && existsSync(fichier), "Préciser le fichier index.html produit.");
const dossier = resolve("data/livraison");
const navigateur = process.env.CHROME || [
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "/usr/bin/chromium", "/usr/bin/google-chrome"
].find(existsSync);
assert(navigateur, "Définir CHROME avec le chemin du navigateur.");
const chrome = spawn(navigateur, [
    "--headless=new", "--disable-background-networking", "--no-first-run",
    "--disable-sync", "--disable-default-apps", "--disable-gpu",
    "--user-data-dir=" + mkdtempSync(join(dossier, "test-navigateur-")),
    "--remote-debugging-pipe"
], {windowsHide:true, stdio:["ignore","ignore","ignore","pipe","pipe"]});
let tampon = "", id = 0;
const attente = new Map();
const limite = setTimeout(() => { chrome.kill(); throw Error("Navigateur sans réponse"); }, 30000);
chrome.stdio[4].setEncoding("utf8");
chrome.stdio[4].on("data", bloc => {
    tampon += bloc;
    let fin;
    while ((fin = tampon.indexOf("\0")) !== -1) {
        const message = JSON.parse(tampon.slice(0, fin));
        tampon = tampon.slice(fin + 1);
        const appel = attente.get(message.id);
        if (!appel) continue;
        attente.delete(message.id);
        if (message.error) appel.reject(Error(message.error.message));
        else appel.resolve(message.result);
    }
});
function envoyer(method, params={}, sessionId) {
    return new Promise((resolve,reject) => {
        attente.set(++id, {resolve,reject});
        chrome.stdio[3].write(JSON.stringify({id,method,params,sessionId}) + "\0");
    });
}
try {
    const {targetId} = await envoyer("Target.createTarget", {url:"about:blank"});
    const {sessionId} = await envoyer("Target.attachToTarget", {targetId,flatten:true});
    const page = (nom,args) => envoyer(nom,args,sessionId);
    async function lire(expression) {
        const res = await page("Runtime.evaluate", {expression, returnByValue:true});
        assert(!res.exceptionDetails, JSON.stringify(res.exceptionDetails));
        return res.result.value;
    }
    await page("Network.enable");
    await page("Network.emulateNetworkConditions", {offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
    await page("Page.navigate", {url:pathToFileURL(fichier).href});
    for (let n=0;n<100;n++) {
        if (await lire("!!document.querySelector('#demo')")) break;
        await new Promise(r=>setTimeout(r,25));
    }
    assert.equal(await lire("document.querySelectorAll('script,form,input:not([type=radio]),iframe').length"),0);
    for(const width of [320,390,768,1300]){
        await page("Emulation.setDeviceMetricsOverride",{width,height:900,deviceScaleFactor:1,mobile:width<600});
        await lire("document.querySelector('#cite').focus();document.querySelector('#cite').click()");
        for (const [i,texte] of ["1 sur 3","3 sur 3","données insuffisantes"].entries()){
            if(i) for (const type of ["keyDown","keyUp"])
                await page("Input.dispatchKeyEvent",{type,key:"ArrowRight",code:"ArrowRight",windowsVirtualKeyCode:39});
            const visible = await lire("Array.from(document.querySelectorAll('.cas')).filter(e=>e.offsetHeight).map(e=>e.innerText)");
            assert.equal(visible.length,1);
            assert(visible[0].includes(texte), visible[0]);
            assert(await lire("document.documentElement.scrollWidth <= innerWidth"), "Débordement à " + width);
        }
        await lire("document.querySelector('#cite').click();window.scrollTo(0,0)");
        if (process.argv.includes("--captures")) {
            const {data} = await page("Page.captureScreenshot",{format:"png"});
            writeFileSync(join(dossier,"apercu-"+width+".png"), Buffer.from(data,"base64"));
        }
        console.log(width+" px — trois scénarios vérifiés hors ligne");
    }
} finally {
    const sortie = once(chrome,"exit");
    await envoyer("Browser.close");
    await sortie;
    clearTimeout(limite);
}
