function flashMessage(text, time = 2000) {
    const div = document.createElement("div");
    div.className = "flash-msg";
    div.innerText = text;
    document.body.appendChild(div);
    setTimeout(() => div.remove(), time);
}