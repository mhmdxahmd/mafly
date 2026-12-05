# -*- coding: utf-8 -*-
# Duboku 独播库（由 Java 版 Duboku.java 轉寫）
# 不需要 ext。此源走 JSON API，每次請求都要帶 sign / ssid / token。
import base64
import json
import math
import sys
import time
from urllib.parse import quote

import requests

sys.path.append('..')
from base.spider import Spider

API = 'https://api.dbokutv.com'

FILTERS = json.loads(r"""{"1":[{"key":"class","name":"class","value":[{"n":"喜剧","v":"喜剧"},{"n":"爱情","v":"爱情"},{"n":"恐怖","v":"恐怖"},{"n":"动作","v":"动作"},{"n":"科幻","v":"科幻"},{"n":"剧情","v":"剧情"},{"n":"警匪","v":"警匪"},{"n":"战争","v":"战争"},{"n":"犯罪","v":"犯罪"},{"n":"动画","v":"动画"},{"n":"奇幻","v":"奇幻"},{"n":"武侠","v":"武侠"},{"n":"冒险","v":"冒险"},{"n":"悬疑","v":"悬疑"},{"n":"惊悚","v":"惊悚"},{"n":"古装","v":"古装"},{"n":"同性","v":"同性"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"香港","v":"香港"},{"n":"台湾","v":"台湾"},{"n":"韩国","v":"韩国"},{"n":"英国","v":"英国"},{"n":"法国","v":"法国"},{"n":"加拿大","v":"加拿大"},{"n":"澳大利亚","v":"澳大利亚"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"粤语","v":"粤语"},{"n":"韩语","v":"韩语"},{"n":"英语","v":"英语"},{"n":"法语","v":"法语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}],"13":[{"key":"class","name":"class","value":[{"n":"悬疑","v":"悬疑"},{"n":"武侠","v":"武侠"},{"n":"科幻","v":"科幻"},{"n":"都市","v":"都市"},{"n":"爱情","v":"爱情"},{"n":"古装","v":"古装"},{"n":"战争","v":"战争"},{"n":"青春","v":"青春"},{"n":"偶像","v":"偶像"},{"n":"喜剧","v":"喜剧"},{"n":"家庭","v":"家庭"},{"n":"奇幻","v":"奇幻"},{"n":"剧情","v":"剧情"},{"n":"乡村","v":"乡村"},{"n":"年代","v":"年代"},{"n":"警匪","v":"警匪"},{"n":"谍战","v":"谍战"},{"n":"历险","v":"历险"},{"n":"罪案","v":"罪案"},{"n":"宫廷","v":"宫廷"},{"n":"经典","v":"经典"},{"n":"动作","v":"动作"},{"n":"惊悚","v":"惊悚"},{"n":"历史","v":"历史"},{"n":"穿越","v":"穿越"},{"n":"同性","v":"同性"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"香港","v":"香港"},{"n":"台湾","v":"台湾"},{"n":"韩国","v":"韩国"},{"n":"日本","v":"日本"},{"n":"新加坡","v":"新加坡"},{"n":"泰国","v":"泰国"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"更早","v":"更早"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"粤语","v":"粤语"},{"n":"韩语","v":"韩语"},{"n":"泰语","v":"泰语"},{"n":"日语","v":"日语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}],"14":[{"key":"class","name":"class","value":[{"n":"悬疑","v":"悬疑"},{"n":"武侠","v":"武侠"},{"n":"科幻","v":"科幻"},{"n":"都市","v":"都市"},{"n":"爱情","v":"爱情"},{"n":"古装","v":"古装"},{"n":"战争","v":"战争"},{"n":"青春","v":"青春"},{"n":"偶像","v":"偶像"},{"n":"喜剧","v":"喜剧"},{"n":"家庭","v":"家庭"},{"n":"奇幻","v":"奇幻"},{"n":"剧情","v":"剧情"},{"n":"乡村","v":"乡村"},{"n":"年代","v":"年代"},{"n":"警匪","v":"警匪"},{"n":"谍战","v":"谍战"},{"n":"历险","v":"历险"},{"n":"罪案","v":"罪案"},{"n":"宫廷","v":"宫廷"},{"n":"经典","v":"经典"},{"n":"动作","v":"动作"},{"n":"惊悚","v":"惊悚"},{"n":"历史","v":"历史"},{"n":"穿越","v":"穿越"},{"n":"同性","v":"同性"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"香港","v":"香港"},{"n":"台湾","v":"台湾"},{"n":"韩国","v":"韩国"},{"n":"日本","v":"日本"},{"n":"新加坡","v":"新加坡"},{"n":"泰国","v":"泰国"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"更早","v":"更早"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"粤语","v":"粤语"},{"n":"韩语","v":"韩语"},{"n":"泰语","v":"泰语"},{"n":"日语","v":"日语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}],"15":[{"key":"class","name":"class","value":[{"n":"悬疑","v":"悬疑"},{"n":"武侠","v":"武侠"},{"n":"科幻","v":"科幻"},{"n":"都市","v":"都市"},{"n":"爱情","v":"爱情"},{"n":"古装","v":"古装"},{"n":"战争","v":"战争"},{"n":"青春","v":"青春"},{"n":"偶像","v":"偶像"},{"n":"喜剧","v":"喜剧"},{"n":"家庭","v":"家庭"},{"n":"奇幻","v":"奇幻"},{"n":"剧情","v":"剧情"},{"n":"乡村","v":"乡村"},{"n":"年代","v":"年代"},{"n":"警匪","v":"警匪"},{"n":"谍战","v":"谍战"},{"n":"历险","v":"历险"},{"n":"罪案","v":"罪案"},{"n":"宫廷","v":"宫廷"},{"n":"经典","v":"经典"},{"n":"动作","v":"动作"},{"n":"惊悚","v":"惊悚"},{"n":"历史","v":"历史"},{"n":"穿越","v":"穿越"},{"n":"同性","v":"同性"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"香港","v":"香港"},{"n":"台湾","v":"台湾"},{"n":"韩国","v":"韩国"},{"n":"日本","v":"日本"},{"n":"新加坡","v":"新加坡"},{"n":"泰国","v":"泰国"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"更早","v":"更早"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"粤语","v":"粤语"},{"n":"韩语","v":"韩语"},{"n":"泰语","v":"泰语"},{"n":"日语","v":"日语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}],"2":[{"key":"class","name":"class","value":[{"n":"悬疑","v":"悬疑"},{"n":"武侠","v":"武侠"},{"n":"科幻","v":"科幻"},{"n":"都市","v":"都市"},{"n":"爱情","v":"爱情"},{"n":"古装","v":"古装"},{"n":"战争","v":"战争"},{"n":"青春","v":"青春"},{"n":"偶像","v":"偶像"},{"n":"喜剧","v":"喜剧"},{"n":"家庭","v":"家庭"},{"n":"奇幻","v":"奇幻"},{"n":"剧情","v":"剧情"},{"n":"乡村","v":"乡村"},{"n":"年代","v":"年代"},{"n":"警匪","v":"警匪"},{"n":"谍战","v":"谍战"},{"n":"历险","v":"历险"},{"n":"罪案","v":"罪案"},{"n":"宫廷","v":"宫廷"},{"n":"经典","v":"经典"},{"n":"动作","v":"动作"},{"n":"惊悚","v":"惊悚"},{"n":"历史","v":"历史"},{"n":"穿越","v":"穿越"},{"n":"同性","v":"同性"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"香港","v":"香港"},{"n":"台湾","v":"台湾"},{"n":"韩国","v":"韩国"},{"n":"日本","v":"日本"},{"n":"新加坡","v":"新加坡"},{"n":"泰国","v":"泰国"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"更早","v":"更早"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"粤语","v":"粤语"},{"n":"韩语","v":"韩语"},{"n":"泰语","v":"泰语"},{"n":"日语","v":"日语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}],"20":[{"key":"class","name":"class","value":[{"n":"悬疑","v":"悬疑"},{"n":"武侠","v":"武侠"},{"n":"科幻","v":"科幻"},{"n":"都市","v":"都市"},{"n":"爱情","v":"爱情"},{"n":"古装","v":"古装"},{"n":"战争","v":"战争"},{"n":"青春","v":"青春"},{"n":"偶像","v":"偶像"},{"n":"喜剧","v":"喜剧"},{"n":"家庭","v":"家庭"},{"n":"奇幻","v":"奇幻"},{"n":"剧情","v":"剧情"},{"n":"乡村","v":"乡村"},{"n":"年代","v":"年代"},{"n":"警匪","v":"警匪"},{"n":"谍战","v":"谍战"},{"n":"历险","v":"历险"},{"n":"罪案","v":"罪案"},{"n":"宫廷","v":"宫廷"},{"n":"经典","v":"经典"},{"n":"动作","v":"动作"},{"n":"惊悚","v":"惊悚"},{"n":"历史","v":"历史"},{"n":"穿越","v":"穿越"},{"n":"同性","v":"同性"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"香港","v":"香港"},{"n":"台湾","v":"台湾"},{"n":"韩国","v":"韩国"},{"n":"日本","v":"日本"},{"n":"新加坡","v":"新加坡"},{"n":"泰国","v":"泰国"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"更早","v":"更早"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"粤语","v":"粤语"},{"n":"韩语","v":"韩语"},{"n":"泰语","v":"泰语"},{"n":"日语","v":"日语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}],"21":[{"key":"class","name":"class","value":[{"n":"悬疑","v":"悬疑"},{"n":"武侠","v":"武侠"},{"n":"科幻","v":"科幻"},{"n":"都市","v":"都市"},{"n":"爱情","v":"爱情"},{"n":"古装","v":"古装"},{"n":"战争","v":"战争"},{"n":"青春","v":"青春"},{"n":"偶像","v":"偶像"},{"n":"喜剧","v":"喜剧"},{"n":"家庭","v":"家庭"},{"n":"奇幻","v":"奇幻"},{"n":"剧情","v":"剧情"},{"n":"乡村","v":"乡村"},{"n":"年代","v":"年代"},{"n":"警匪","v":"警匪"},{"n":"谍战","v":"谍战"},{"n":"历险","v":"历险"},{"n":"罪案","v":"罪案"},{"n":"宫廷","v":"宫廷"},{"n":"经典","v":"经典"},{"n":"动作","v":"动作"},{"n":"惊悚","v":"惊悚"},{"n":"历史","v":"历史"},{"n":"穿越","v":"穿越"},{"n":"同性","v":"同性"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"香港","v":"香港"},{"n":"台湾","v":"台湾"},{"n":"韩国","v":"韩国"},{"n":"日本","v":"日本"},{"n":"新加坡","v":"新加坡"},{"n":"泰国","v":"泰国"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"更早","v":"更早"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"粤语","v":"粤语"},{"n":"韩语","v":"韩语"},{"n":"泰语","v":"泰语"},{"n":"日语","v":"日语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}],"3":[{"key":"class","name":"class","value":[{"n":"真人秀","v":"真人秀"},{"n":"选秀","v":"选秀"},{"n":"竞演","v":"竞演"},{"n":"情感","v":"情感"},{"n":"旅游","v":"旅游"},{"n":"音乐","v":"音乐"},{"n":"美食","v":"美食"},{"n":"纪实","v":"纪实"},{"n":"生活","v":"生活"},{"n":"游戏互动","v":"游戏互动"},{"n":"竞技","v":"竞技"},{"n":"搞笑","v":"搞笑"},{"n":"脱口秀","v":"脱口秀"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"韩国","v":"韩国"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"更早","v":"更早"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"韩语","v":"韩语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}],"4":[{"key":"class","name":"class","value":[{"n":"悬疑","v":"悬疑"},{"n":"武侠","v":"武侠"},{"n":"科幻","v":"科幻"},{"n":"都市","v":"都市"},{"n":"爱情","v":"爱情"},{"n":"古装","v":"古装"},{"n":"战争","v":"战争"},{"n":"青春","v":"青春"},{"n":"偶像","v":"偶像"},{"n":"喜剧","v":"喜剧"},{"n":"家庭","v":"家庭"},{"n":"奇幻","v":"奇幻"},{"n":"剧情","v":"剧情"},{"n":"乡村","v":"乡村"},{"n":"年代","v":"年代"},{"n":"警匪","v":"警匪"},{"n":"谍战","v":"谍战"},{"n":"历险","v":"历险"},{"n":"罪案","v":"罪案"},{"n":"宫廷","v":"宫廷"},{"n":"经典","v":"经典"},{"n":"动作","v":"动作"},{"n":"惊悚","v":"惊悚"},{"n":"历史","v":"历史"},{"n":"穿越","v":"穿越"},{"n":"同性","v":"同性"}]},{"key":"area","name":"area","value":[{"n":"大陆","v":"大陆"},{"n":"香港","v":"香港"},{"n":"台湾","v":"台湾"},{"n":"韩国","v":"韩国"},{"n":"日本","v":"日本"},{"n":"新加坡","v":"新加坡"},{"n":"泰国","v":"泰国"}]},{"key":"year","name":"year","value":[{"n":"2025","v":"2025"},{"n":"2024","v":"2024"},{"n":"2023","v":"2023"},{"n":"2022","v":"2022"},{"n":"2021","v":"2021"},{"n":"2020","v":"2020"},{"n":"2019","v":"2019"},{"n":"2018","v":"2018"},{"n":"2017","v":"2017"},{"n":"更早","v":"更早"}]},{"key":"lang","name":"lang","value":[{"n":"国语","v":"国语"},{"n":"粤语","v":"粤语"},{"n":"韩语","v":"韩语"},{"n":"泰语","v":"泰语"},{"n":"日语","v":"日语"}]},{"key":"letter","name":"letter","value":[{"n":"A","v":"A"},{"n":"B","v":"B"},{"n":"C","v":"C"},{"n":"D","v":"D"},{"n":"E","v":"E"},{"n":"F","v":"F"},{"n":"G","v":"G"},{"n":"H","v":"H"},{"n":"I","v":"I"},{"n":"J","v":"J"},{"n":"K","v":"K"},{"n":"L","v":"L"},{"n":"M","v":"M"},{"n":"N","v":"N"},{"n":"O","v":"O"},{"n":"P","v":"P"},{"n":"Q","v":"Q"},{"n":"R","v":"R"},{"n":"S","v":"S"},{"n":"T","v":"T"},{"n":"U","v":"U"},{"n":"V","v":"V"},{"n":"W","v":"W"},{"n":"X","v":"X"},{"n":"Y","v":"Y"},{"n":"Z","v":"Z"},{"n":"0~9","v":"0~9"}]},{"key":"by","name":"by","value":[{"n":"时间","v":""},{"n":"人气","v":"人气"},{"n":"评分","v":"评分"}]}]}""")


class JavaRandom:
    """java.util.Random 的完整複製，簽名參數必須與 Java 版產生一致的序列。"""

    def __init__(self, seed):
        self.seed = (seed ^ 0x5DEECE66D) & ((1 << 48) - 1)

    def _next(self, bits):
        self.seed = (self.seed * 0x5DEECE66D + 0xB) & ((1 << 48) - 1)
        r = self.seed >> (48 - bits)
        if r >= 1 << 31:  # 只有 32 位元時才需要轉成有號 int32
            r -= 1 << 32
        return r

    def next_int(self, bound):
        r = self._next(31)
        m = bound - 1
        if (bound & m) == 0:
            return (bound * r) >> 31
        u = r
        while True:
            r = u % bound
            if u - r + m < (1 << 31):
                return r
            u = self._next(31)


class Spider(Spider):
    def getName(self):
        return '獨播庫'

    def init(self, extend=''):
        pass

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    def destroy(self):
        pass

    # ---------- 簽名 / 解碼 ----------
    @staticmethod
    def rand_str(length, seed_add, mode):
        rnd = JavaRandom(int(time.time()) + seed_add)
        if mode == 33:
            chars = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
        elif mode == 88:
            chars = 'XYZ0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVW'
        else:
            chars = ''.join(chr(i) for i in range(mode, mode + 62))
        return ''.join(chars[rnd.next_int(len(chars))] for _ in range(length))

    def sign(self):
        t = int(time.time())
        n = JavaRandom(t).next_int(800000000) % 800000001
        ms = str(int(time.time() * 1000))
        s = str(100000000 + n) + str(900000000 - n)
        k = min(len(s), len(ms))
        mixed = ''.join(s[i] + ms[i] for i in range(k)) + s[k:] + ms[k:]
        # Android Base64.DEFAULT：76 字元換行並在結尾補 \n，跟 Python encodebytes 相同
        ssid = base64.encodebytes(mixed.encode()).decode().replace('=', '.')
        sign = self.rand_str(60, 60 + t, 33)
        token = self.rand_str(38, t + 38, 88)
        return '?sign=%s&ssid=%s&token=%s' % (sign, ssid, token)

    @staticmethod
    def dec(s):
        """每 10 個字元一組反轉 → '.' 換回 '=' → base64 解碼"""
        out = ''.join(s[i:i + 10][::-1] for i in range(0, len(s), 10)).replace('.', '=')
        out += '=' * (-len(out) % 4)
        return base64.b64decode(out).decode('utf-8', 'replace')

    @staticmethod
    def headers():
        return {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
            'Connection': 'Keep-Alive',
            'Referer': 'https://www.duboku.tv/',
        }

    def get_json(self, path, extra=''):
        url = API + path + self.sign() + extra
        try:
            r = requests.get(url, headers=self.headers(), timeout=15)
            if r.status_code != 200:
                print('[獨播庫] HTTP %s  %s' % (r.status_code, path))
                return None
            return r.json()
        except Exception as e:
            print('[獨播庫] 請求失敗 %s : %r' % (path, e))
            return None

    def to_vod(self, d):
        try:
            if 'Tag' in d:
                remark = d['Tag']
            elif 'Rating' in d:
                remark = '%s分' % d['Rating']
            else:
                remark = ''
            return {
                'vod_id': self.dec(d['DId']),
                'vod_name': d['Name'],
                'vod_pic': self.dec(d['TnId']),
                'vod_remarks': remark,
            }
        except Exception as e:
            print('[獨播庫] to_vod 解析失敗 %r  %s' % (e, str(d)[:120]))
            return None

    def to_vods(self, items):
        out = []
        for v in items or []:
            if isinstance(v, dict):
                vod = self.to_vod(v)
                if vod:
                    out.append(vod)
        return out

    # ---------- 首頁 ----------
    def _home_videos(self):
        data = self.get_json('/home')
        if isinstance(data, dict):  # 兼容外層包了一層的情況
            data = data.get('Data') or data.get('data') or data.get('List') or [data]
        videos = []
        for block in data or []:
            if isinstance(block, dict):
                videos += self.to_vods(block.get('VodList'))

        # /home 本身只有一頁、數量有限；首頁沒辦法分頁，
        # 所以另外把各分類前幾頁的最新內容併進來，往下翻才會有足夠的影片。
        cats = ['1', '2', '3', '4', '21', '20', '13', '15', '14']
        pages = [1, 2]
        paths = ['/vodshow/%s--------%d---' % (c, p) for p in pages for c in cats]

        def fetch(path):
            d = self.get_json(path)
            if isinstance(d, list):
                return self.to_vods(d)
            if isinstance(d, dict):
                return self.to_vods(d.get('VodList'))
            return []

        try:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=6) as ex:
                results = list(ex.map(fetch, paths))
        except Exception as e:
            print('[獨播庫] 首頁補充分類失敗 %r' % e)
            results = []

        # 交錯排列，讓不同分類的影片混在一起，而不是整排同一類
        mixed = []
        for i in range(max([len(r) for r in results] or [0])):
            for r in results:
                if i < len(r):
                    mixed.append(r[i])

        seen, out = set(), []
        for v in videos + mixed:
            if v['vod_id'] not in seen:
                seen.add(v['vod_id'])
                out.append(v)
        return out

    def homeContent(self, filter):
        ids = ['1', '2', '3', '4', '21', '20', '13', '15', '14']
        names = ['电影', '电视剧', '综艺', '动漫', '短剧', '港剧', '陆剧', '日韩剧', '台泰剧']
        classes = [{'type_id': i, 'type_name': n} for i, n in zip(ids, names)]
        return {'class': classes, 'list': self._home_videos(), 'filters': FILTERS}

    def homeVideoContent(self):
        # 很多 TVBox 版本是靠這個方法取首頁影片卡，原本寫 pass 會回傳 None
        return {'list': self._home_videos()}

    # ---------- 分類 ----------
    def categoryContent(self, tid, pg, filter, extend):
        extend = extend or {}
        pg = int(pg or 1)
        cate = extend.get('cateId') or tid
        area = extend.get('area', '')
        year = extend.get('year', '')
        by = extend.get('by', '')
        cls = extend.get('class', '')
        lang = extend.get('lang', '')
        letter = extend.get('letter', '')
        path = '/vodshow/%s-%s-%s-%s-%s-%s---%s---%s' % (cate, area, by, cls, lang, letter, pg, year)
        data = self.get_json(path)
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict):
            items = data.get('VodList', [])
        else:
            items = []
        videos = self.to_vods(items)
        print('[獨播庫] 分類 %s -> %d 筆  (extend=%s)' % (path, len(videos), extend))
        # limit 要跟實際每頁筆數一致：有些 App 發現「回傳筆數 < limit」就當成最後一頁而停止載入
        limit = len(videos) or 48
        if videos:
            return {'list': videos, 'page': pg, 'pagecount': pg + 1000,
                    'limit': limit, 'total': (pg + 1000) * limit}
        # 本頁沒資料：把總頁數設成當前頁，App 才不會一直重試
        return {'list': [], 'page': pg, 'pagecount': pg, 'limit': 48, 'total': 0}

    # ---------- 詳情 ----------
    def detailContent(self, ids):
        vid = ids[0]
        d = self.get_json(vid)
        if not d:
            return {'list': []}
        name = d.get('Name', '')
        eps = []
        for p in d.get('Playlist', []):
            ep = p['EpisodeName']
            eps.append('%s$%s|%s|%s' % (ep, self.dec(p['VId']), ep, name))
        actor = d.get('Actor', '')
        if isinstance(actor, list):
            actor = ','.join(actor)
        vod = {
            'vod_id': vid,
            'vod_name': name,
            'vod_pic': self.dec(d['TnId']),
            'vod_year': d.get('ReleaseYear', ''),
            'vod_content': d.get('Description', ''),
            'vod_actor': actor,
            'vod_director': d.get('Director', ''),
        }
        if eps:
            vod['vod_play_from'] = '独播库'
            vod['vod_play_url'] = '#'.join(eps)
        return {'list': [vod]}

    # ---------- 搜尋 ----------
    def searchContent(self, key, quick, pg='1'):
        data = self.get_json('/vodsearch', '&wd=' + quote(key)) or []
        return {'list': self.to_vods(data if isinstance(data, list) else []), 'page': int(pg)}

    # ---------- 播放 ----------
    def playerContent(self, flag, id, vipFlags):
        path = id.split('|')[0]
        d = self.get_json(path) or {}
        url = self.dec(d['HId']) if d.get('HId') else ''
        header = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                          '(KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
            'origin': 'https://w.duboku.io',
            'referer': 'https://w.duboku.io/',
        }
        return {'parse': 0, 'playUrl': '', 'url': url, 'header': header}

    def localProxy(self, param):
        pass
