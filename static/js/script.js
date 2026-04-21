document.getElementById("brand").addEventListener("change", function () {

    fetch("/get_dealers", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({brand: this.value})
    })
    .then(res => res.json())
    .then(data => {

        let dealerSelect = document.getElementById("dealers");
        dealerSelect.innerHTML = "";

        data.forEach(d => {
            let opt = document.createElement("option");
            opt.value = d;
            opt.textContent = d;
            dealerSelect.appendChild(opt);
        });

    });
});