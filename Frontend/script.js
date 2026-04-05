async function processMedia(){

    const url = document.getElementById("url").value
    const operation = document.getElementById("operation").value
    const resultDiv = document.getElementById("result")

    resultDiv.innerHTML = "Processing..."

    try{

        const response = await fetch("http://127.0.0.1:8000/process",{

            method:"POST",

            headers:{
                "Content-Type":"application/json"
            },

            body: JSON.stringify({
                url: url,
                operation: operation
            })
        })

        const data = await response.json()

        if(data.status === "success"){

            resultDiv.innerHTML = "Output file: " + data.output

        }else{

            resultDiv.innerHTML = "Error: " + data.message

        }

    }catch(error){

        resultDiv.innerHTML = "Server error"

    }

}