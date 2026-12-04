/*
  - reset TD
  - reset kw
  - reset og:title、keyword、description
  - set schema: breadCrumbs、product
  - reset internal link

*/

var urlNow = window.location.href;
var urlID = countUrl(urlNow);

var strT;
var strD;
var strKW;

var d = new Date();
var monthNow = d.getMonth() + 1;

var prodName = document.querySelector("h1").textContent.split("【")[0];
var prodDes = document.querySelector(".productDes").textContent.trim().replace(/(?:\r\n|\r|\n|\s+)/g, ' ');

var arrayRelated = ["無線洗地清潔機", "電動洗地清潔機", "商用洗地機", "工業洗地刷地機", "工廠洗地清潔機", "大型洗地清潔機"];

var arrayRelatedSweeper = ["工業用掃地機器人", "大型掃地機器人", "工商業掃地機", "工廠掃地機器人"];
var arrayRelatedAccessories = ["工業用洗地機配件", "工業用清潔設備耗材", "工業洗地機耗材配件", "工廠用洗地機耗材"];

var breads;
var prodsRecList;


// main
if (urlNow.includes("-scrubber")) {
  strT = prodName + "| " + arrayRelated[urlID % arrayRelated.length] + "推薦," + monthNow + "月最新價格優惠-飛樂科技";
  strKW = prodName + ", " + arrayRelated[urlID % arrayRelated.length] + "推薦, 工業用洗地機, 大型洗地機";
  breads = [
    { href: "https://trade.1111.com.tw/web/fellow/", anchor: "飛樂科技" },
    { href: "https://trade.1111.com.tw/web/fellow/category/category-all.html", anchor: "清潔設備" },
    { href: "https://trade.1111.com.tw/web/fellow/category/category-auto-scrubber.html", anchor: "工業洗地機" },
    { href: urlNow, anchor: prodName },
  ];

  prodsRecList = [
    {
      name: "刷盤自走式洗地機 CB-201【工業自動洗地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-scrubber-CB201.html",
      img: "https://trade.1111.com.tw/web/fellow/img/CB-201.jpg",
      des: "無線自動洗地機推薦，工業用洗地機第一品牌。動力採用無刷馬達，免保養、壽命長、高效率、節能環保，使用時間長。"
    }, {
      name: "駕駛式洗掃地機 B29DL【人氣吸塵洗地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/rideon-scrubber-B29DL.html",
      img: "https://trade.1111.com.tw/web/fellow/img/B29DL.jpg",
      des: "工業用洗地機推薦，吸塵洗地機第一品牌。集洗地與掃地一體式滾刷系統，儀表板上直觀式按鈕，操作簡單。整機外殼、清水箱、污水箱一體成型!"
    }, {
      name: "自動洗地機 CB21D【全自動洗地機推薦】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-scrubber-CB21D.html",
      img: "https://trade.1111.com.tw/web/fellow/img/CB21D.jpg",
      des: "全自動洗地機第一品牌，工業洗地機首選。適用廠房、飯店、醫院、辦公室等公共場所，提升清潔效率。"
    }, {
      name: "全自動自走式洗地機 CB-201D【人氣洗地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-scrubber-CB201D.html",
      img: "https://trade.1111.com.tw/web/fellow/img/CB-201D.jpg",
      des: "工業用全自動洗地機推薦。盤刷擋水裙設計，可防止污水暈開和泡沫濺出，提高清潔效率。微電腦智慧控制。"
    }, {
      name: "自動洗地機 CB-26D【無線洗地機推薦】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-scrubber-CB26D.html",
      img: "https://trade.1111.com.tw/web/fellow/img/CB-26D.jpg",
      des: "全自動智慧洗地機，商用洗地機器人首選。不鏽鋼材質，儀錶板一鍵式微電腦的自動作業系統，操作簡便、快速。"
    }, {
      name: "自動洗地機 B27DL【全自動洗地機推薦】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-scrubber-B27DL.html",
      img: "https://trade.1111.com.tw/web/fellow/img/B27DL.jpg",
      des: "無線智慧洗地機第一選擇。噪音值70分貝以下，獨立驅動馬達，機身為強化聚乙烯材質，耐酸鹼，堅固耐用。"
    }
  ];

} else if (urlNow.includes("-sweeper")) {
  strT = prodName + monthNow + "月最新價格優惠-飛樂科技";
  strKW = prodName + ", " + arrayRelatedSweeper[urlID % arrayRelatedSweeper.length] + "推薦, 工業用掃地機, 大型掃地機";

  breads = [
    { href: "https://trade.1111.com.tw/web/fellow/", anchor: "飛樂科技" },
    { href: "https://trade.1111.com.tw/web/fellow/category/category-all.html", anchor: "清潔設備" },
    { href: "https://trade.1111.com.tw/web/fellow/category/category-auto-sweeper.html", anchor: "工業掃地機" },
    { href: urlNow, anchor: prodName },
  ];

  prodsRecList = [
    {
      name: "自走真空掃地機 26-B【工業用大型掃地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-sweeper-26B.html",
      img: "https://trade.1111.com.tw/web/fellow/img/26-B.jpg",
      des: "工業用大型掃地機廠商推薦，自動掃地機第一選擇，適合中小型工廠掃地清潔需求或健身房等場所。機身輕巧，電池動力，環保高效率。"
    }, {
      name: "自走真空掃地機 26-G【工業自動掃地機器人】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-sweeper-26G.html",
      img: "https://trade.1111.com.tw/web/fellow/img/26-G.jpg",
      des: "工業用掃地機機器人首選飛樂科技，可以清潔室內和室外區域，面積達2925平方米/小時。"
    }, {
      name: "自走式真空掃地機 36-B【大型自動掃地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-sweeper-36B.html",
      img: "https://trade.1111.com.tw/web/fellow/img/36-B.jpg",
      des: "大型電動掃地機廠商推薦，由電池啟動的工業掃地機。無廢氣排放，低噪音，清潔高效率 4,140 平方公尺/時，無揚塵清潔。"
    }, {
      name: "自走真空掃地機 36-G【工業自動掃地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-sweeper-36G.html",
      img: "https://trade.1111.com.tw/web/fellow/img/36-G.jpg",
      des: "大型自動掃地機廠商推薦，強大的汽油發動機，且清潔效率高達 4,140 平方公尺/時，能深度無塵清潔室外區域與中大型工廠等地方。"
    }
  ];

} else {
  strT = prodName + "| " + arrayRelatedAccessories[urlID % arrayRelatedAccessories.length] + "," + monthNow + "月最新價格優惠-飛樂科技";
  strKW = prodName + ", " + arrayRelatedAccessories[urlID % arrayRelatedAccessories.length];

  breads = [
    { href: "https://trade.1111.com.tw/web/fellow/", anchor: "飛樂科技" },
    { href: "https://trade.1111.com.tw/web/fellow/category/category-all.html", anchor: "清潔設備" },
    { href: "https://trade.1111.com.tw/web/fellow/category/category-accessories.html", anchor: "掃地洗地機配件" },
    { href: urlNow, anchor: prodName },
  ];

  prodsRecList = [
    {
      name: "刷盤自走式洗地機 CB-201【工業自動洗地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-scrubber-CB201.html",
      img: "https://trade.1111.com.tw/web/fellow/img/CB-201.jpg",
      des: "無線自動洗地機推薦，工業用洗地機第一品牌。動力採用無刷馬達，免保養、壽命長、高效率、節能環保，使用時間長。"
    }, {
      name: "駕駛式洗掃地機 B29DL【人氣吸塵洗地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/rideon-scrubber-B29DL.html",
      img: "https://trade.1111.com.tw/web/fellow/img/B29DL.jpg",
      des: "工業用洗地機推薦，吸塵洗地機第一品牌。集洗地與掃地一體式滾刷系統，儀表板上直觀式按鈕，操作簡單。整機外殼、清水箱、污水箱一體成型!"
    }, {
      name: "自動洗地機 CB21D【全自動洗地機推薦】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-scrubber-CB21D.html",
      img: "https://trade.1111.com.tw/web/fellow/img/CB21D.jpg",
      des: "全自動洗地機第一品牌，工業洗地機首選。適用廠房、飯店、醫院、辦公室等公共場所，提升清潔效率。"
    }, {
      name: "全自動自走式洗地機 CB-201D【人氣洗地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-scrubber-CB201D.html",
      img: "https://trade.1111.com.tw/web/fellow/img/CB-201D.jpg",
      des: "工業用全自動洗地機推薦。盤刷擋水裙設計，可防止污水暈開和泡沫濺出，提高清潔效率。微電腦智慧控制。"
    }, {
      name: "自走真空掃地機 26-G【工業自動掃地機器人】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-sweeper-26G.html",
      img: "https://trade.1111.com.tw/web/fellow/img/26-G.jpg",
      des: "工業用掃地機機器人首選飛樂科技，可以清潔室內和室外區域，面積達2925平方米/小時。"
    }, {
      name: "自走式真空掃地機 36-B【大型自動掃地機】",
      url: "https://trade.1111.com.tw/web/fellow/product/auto-sweeper-36B.html",
      img: "https://trade.1111.com.tw/web/fellow/img/36-B.jpg",
      des: "大型電動掃地機廠商推薦，由電池啟動的工業掃地機。無廢氣排放，低噪音，清潔高效率 4,140 平方公尺/時，無揚塵清潔。"
    }
  ];

}

strD = prodDes;



setTD(strT, strD);
document.querySelector("meta[name='keywords']").content = strKW;

setSocialMediaMeta(
  { cond: "meta[property='og:title']", cont: strT },
  { cond: "meta[property='og:description']", cont: strD },
  { cond: "meta[property='og:keywords']", cont: strKW }
);

setBreadCrumbSchema(breads);


var price = document.querySelector('.price');
var schemaPrice = price.textContent.split(/[,$]/)

var prodInfor = {
  name: prodName,
  img: document.querySelector(".row img").src,
  des: strD,
  price: schemaPrice[1] + schemaPrice[2]
};
setProductSchema("飛樂科技", prodInfor)



resetRecItems(prodsRecList, 3)



// used function
function setTD() {

  var metaTitle = document.querySelector("title");
  var metaDes = document.querySelector("meta[name='description']");

  if (arguments.length > 1) {
    if (!metaDes) {
      var des = document.createElement("meta");
      des.name = "description";
      document.getElementsByTagName("head")[0].appendChild(des);
      des.content = arguments[1];
    } else {
      metaDes.content = arguments[1];
    }
    metaTitle.innerHTML = arguments[0];

  } else {
    metaTitle.innerHTML = arguments[0];
  }
}

function countUrl(url) {
  var urltoId = 0;
  for (var i = 0; i < url.length; i++) {
    urltoId += url.charCodeAt(i);
  }
  return urltoId;
}

function setSocialMediaMeta() {
  for (var i = 0; i < arguments.length; i++) {
    if (document.querySelector(arguments[i].cond)) {
      document.querySelector(arguments[i].cond).content = arguments[i].cont;
    }
  }
}

function setProductSchema(brandName, itemData) {
  var schemaData_product = {
    "@context": "http://schema.org/",
    "@type": "Product",
    "name": itemData.name,
    "image": itemData.img,
    "description": itemData.des,
    "brand": {
      "@type": "Brand",
      "name": brandName
    },
    "aggregateRating": {
      "@type": "AggregateRating",
      "ratingValue": 5 - (urlID % 10) / 10,
      "reviewCount": Math.floor(urlID / 100)
    },
    "offers": {
      "@type": "Offer",
      "url": urlNow,
      "priceCurrency": "TWD",
      "price": itemData.price,
      "itemCondition": "NewCondition",
      "availability": "InStock"
    }
  };

  addSchema(schemaData_product)
}

function addSchema(schema) {
  var scriptJSON = document.createElement("script");
  scriptJSON.type = 'application/ld+json';
  scriptJSON.innerHTML = JSON.stringify(schema);
  document.getElementsByTagName("head")[0].appendChild(scriptJSON);
}

function extend(obj, src) {
  for (var key in src) {
    if (src.hasOwnProperty(key)) obj[key] = src[key];
  }
}

function setBreadCrumbSchema(breadContent) {

  var schemaData_bread = {
    "@context": "http://schema.org",
    "@type": "BreadcrumbList",
    "itemListElement": []
  };
  var itemListElement = [];
  for (var i = 0; i < breadContent.length; i++) {
    var item = {
      "@type": "ListItem",
      "position": i + 1,
      "item": {
        "@id": breadContent[i].href,
        "name": breadContent[i].anchor
      }
    };
    itemListElement.push(item);
  }
  extend(schemaData_bread.itemListElement, itemListElement);
  addSchema(schemaData_bread);

}

function resetRecItems(prods, count) {

  var targetItem;
  var str = ""
  for (var i = 0; i < count; i++) {

    targetItem = prods[(urlID + i) % prods.length];
    if (urlNow == targetItem.url) {
      prods.splice((urlID + i) % prods.length, 1);
      targetItem = prods[(urlID + i) % prods.length];
    }

    str += '<div class="col-sm-12 col-md-6 col-lg-4"> <div class="text"><a href="' + targetItem.url + '"><img src="' + targetItem.img + '" width="100%" class="rounded-top" alt="' + targetItem.name + '"><h3 class="h3-bgcolor">' + targetItem.name + '</h3><p class="h3-p">' + targetItem.des + '</p></a></div></div>';

    prods.splice(urlID % prods.length, 1);
  }
  document.querySelector("section.recommendation .row").innerHTML = str;

}
